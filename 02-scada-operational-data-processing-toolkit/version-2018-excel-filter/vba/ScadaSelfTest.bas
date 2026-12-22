Attribute VB_Name = "ScadaSelfTest"
Option Explicit
' SCADA-02 - self-tests. Run: RunScadaSelfTests (Alt+F8). Expected values are written by hand
' from docs/temporal-contract.md (they are NOT computed by the filter). The test cases are written by hand.

Private mPass As Long
Private mFail As Long
Private mLog As String

Private Sub Check(ByVal name As String, ByVal cond As Boolean)
    If cond Then
        mPass = mPass + 1
    Else
        mFail = mFail + 1
        mLog = mLog & "FAIL: " & name & vbLf
    End If
End Sub

Private Function Run(ByVal csvText As String, ByVal tsChoice As String, ByVal stepS As Long, _
                     ByVal startText As String, ByVal endText As String, ByVal useRanges As Boolean, _
                     ByRef res As ScadaResult) As Long
    ' returns the VBA error number (0 = none)
    Dim raw() As String, t As ScadaTable, sk As Double, d As Long
    On Error Resume Next
    ScadaIO.LoadCsvText csvText, raw
    If Err.Number = 0 Then ScadaMain.FilterTable raw, tsChoice, stepS, startText, endText, useRanges, t, res, sk, d
    Run = Err.Number
    On Error GoTo 0
End Function

Private Function P2(ByVal n As Long) As String
    P2 = Right$("0" & CStr(n), 2)
End Function

Private Function Hms(ByVal secs As Long) As String
    Hms = P2(secs \ 3600) & ":" & P2((secs \ 60) Mod 60) & ":" & P2(secs Mod 60)
End Function

' rows "2026-03-14 hh:mm:ss,<secs>" every `everyS` seconds over [0, totalS)
Private Function Series(ByVal everyS As Long, ByVal totalS As Long) As String
    Dim s As Long, out As String
    out = "timestamp,v" & vbLf
    For s = 0 To totalS - 1 Step everyS
        out = out & "2026-03-14 " & Hms(s) & "," & s & vbLf
    Next s
    Series = out
End Function

Public Function SelfTestReport() As String
    Dim res As ScadaResult, e As Long, csv As String, k As Long
    mPass = 0: mFail = 0: mLog = ""

    ' 1. counts per day (contract section 2)
    csv = Series(600, 86400)
    e = Run(csv, "", 600, "2026-03-14", "", False, res)
    Check "day/10min no error", e = 0
    Check "day/10min expected 144", res.Expected = 144
    Check "day/10min ok 144", res.Ok = 144 And res.Missing = 0
    e = Run(csv, "", 3600, "2026-03-14", "", False, res)
    Check "day/60min expected 24", res.Expected = 24
    Check "day/60min ok 24", res.Ok = 24
    e = Run(csv, "", 600, "2026-03-14 00:00:00", "2026-03-14 12:00:00", False, res)
    Check "shift/10min 72", res.Expected = 72 And res.Ok = 72 And res.OutOfWindow = 72
    e = Run(csv, "", 3600, "2026-03-14 00:00:00", "2026-03-14 12:00:00", False, res)
    Check "shift/60min 12", res.Expected = 12
    e = Run(csv, "", 600, "2026-03-14 20:00:00", "2026-03-15 08:00:00", False, res)
    Check "shift across midnight keeps 72 marks", res.Expected = 72 And res.Ok = 24 And res.Missing = 48

    ' 2. never the nearest row
    csv = "timestamp,v" & vbLf & "2026-03-14 00:00:00,1" & vbLf & "2026-03-14 00:09:59,2" & vbLf & _
          "2026-03-14 00:10:01,3" & vbLf & "2026-03-14 00:20:00,4" & vbLf
    e = Run(csv, "", 600, "2026-03-14", "2026-03-14 00:30:00", False, res)
    Check "nearest: statuses", res.Status(1) = "ok" And res.Status(2) = "missing" And res.Status(3) = "ok"
    Check "nearest: values", res.Values(1, 1) = "1" And res.Values(3, 1) = "4"

    ' 3. fractional seconds
    csv = "timestamp,v" & vbLf & "2026-03-14 00:00:00,1" & vbLf & "2026-03-14 00:10:00.000,2" & vbLf & _
          "2026-03-14 00:20:00.4,3" & vbLf
    e = Run(csv, "", 600, "2026-03-14", "2026-03-14 00:30:00", False, res)
    Check "fraction: .000 matches, .4 does not", res.Ok = 2 And res.Missing = 1 And res.Status(3) = "missing"

    ' 4. midnight belongs to the next day; literal 24:00:00 is an invalid timestamp
    csv = "timestamp,v" & vbLf & "2026-03-14 23:50:00,1" & vbLf & "2026-03-15 00:00:00,2" & vbLf & _
          "2026-03-15 24:00:00,3" & vbLf
    e = Run(csv, "", 600, "2026-03-14", "", False, res)
    Check "midnight: day D", res.Ok = 1 And res.Missing = 143 And res.OutOfWindow = 1 And res.InvalidTimestamp = 1
    e = Run(csv, "", 600, "2026-03-15", "", False, res)
    Check "midnight: day D+1", res.Ok = 1 And res.Status(1) = "ok" And res.OutOfWindow = 1 And res.InvalidTimestamp = 1

    ' 5. shifted header / header not found
    csv = "# export" & vbLf & "line two" & vbLf & vbLf & "timestamp,v" & vbLf & "2026-03-14 00:00:00,1" & vbLf & "2026-03-14 00:10:00,2" & vbLf
    e = Run(csv, "", 600, "2026-03-14", "2026-03-14 00:30:00", False, res)
    Check "shifted header", e = 0 And res.Ok = 2 And res.Missing = 1
    e = Run("a,b" & vbLf & "1,2" & vbLf, "", 600, "2026-03-14", "", False, res)
    Check "header not found raises", e = ScadaParse.ERR_HEADER

    ' 6. date and time in separate columns (ISO and day-first) = single column
    csv = "date,time,v" & vbLf & "2026-03-14,00:00:00,1" & vbLf & "2026-03-14,00:10:00,2" & vbLf
    e = Run(csv, "", 600, "2026-03-14", "2026-03-14 00:30:00", False, res)
    Check "date+time pair", e = 0 And res.Ok = 2 And res.Missing = 1
    csv = "fecha;hora;v" & vbLf & "14/03/2026;00:00:00;1" & vbLf & "14/03/2026;00:10:00;2" & vbLf & "03/14/2026;00:20:00;3" & vbLf
    e = Run(csv, "", 600, "2026-03-14", "2026-03-14 00:30:00", False, res)
    Check "fecha+hora, ; delimiter, month-first not guessed", e = 0 And res.Ok = 2 And res.InvalidTimestamp = 1 And res.Status(3) = "missing"

    ' 7. two candidate columns: error without choice, choice changes the result
    csv = "timestamp,datetime,v" & vbLf & "2026-03-14 00:00:00,2026-03-14 00:10:00,1" & vbLf & _
          "2026-03-14 00:10:00,2026-03-14 00:20:00,2" & vbLf
    e = Run(csv, "", 600, "2026-03-14", "2026-03-14 00:30:00", False, res)
    Check "ambiguous raises", e = ScadaParse.ERR_AMBIGUOUS
    e = Run(csv, "timestamp", 600, "2026-03-14", "2026-03-14 00:30:00", False, res)
    Check "choice timestamp", e = 0 And res.Status(1) = "ok" And res.Status(2) = "ok" And res.Status(3) = "missing"
    e = Run(csv, "datetime", 600, "2026-03-14", "2026-03-14 00:30:00", False, res)
    Check "choice datetime", e = 0 And res.Status(1) = "missing" And res.Status(2) = "ok" And res.Status(3) = "ok"
    e = Run(csv, "fecha_hora", 600, "2026-03-14", "", False, res)
    Check "source absent raises", e = ScadaParse.ERR_BAD_REQUEST

    ' 8. duplicates
    csv = "timestamp,v" & vbLf & "2026-03-14 00:00:00,5" & vbLf & "2026-03-14 00:00:00,5.0" & vbLf & _
          "2026-03-14 00:10:00,1" & vbLf & "2026-03-14 00:10:00,2" & vbLf
    e = Run(csv, "", 600, "2026-03-14", "2026-03-14 00:20:00", False, res)
    Check "duplicates collapse / conflict", res.Status(1) = "ok" And res.DuplicatesCollapsed = 1 And res.Status(2) = "conflict" And res.Values(2, 1) = ""

    ' 9. invalid values are flagged, not replaced
    csv = "timestamp,feed_temperature_c,feed_flow_l_min" & vbLf & "2026-03-14 00:00:00,19.9,16.3" & vbLf & _
          "2026-03-14 00:10:00,,16.3" & vbLf & "2026-03-14 00:20:00,-9999,16.3" & vbLf & _
          "2026-03-14 00:30:00,abc,16.3" & vbLf & "2026-03-14 00:40:00,50,16.3" & vbLf & "2026-03-14 00:50:00,19.9,NaN" & vbLf
    e = Run(csv, "", 600, "2026-03-14", "2026-03-14 01:00:00", True, res)
    Check "invalid values ranges on", res.Ok = 1 And res.InvalidValue = 5 And res.BadCols(2) = "feed_temperature_c" And res.BadCols(5) = "feed_temperature_c" And res.BadCols(6) = "feed_flow_l_min"
    Check "invalid values not replaced", res.Values(3, 1) = "-9999" And res.Values(4, 1) = "abc"
    e = Run(csv, "", 600, "2026-03-14", "2026-03-14 01:00:00", False, res)
    Check "range off: 50 is accepted", res.Status(5) = "ok" And res.InvalidValue = 4
    Check "invariant", res.Expected = res.Ok + res.Missing + res.Conflict + res.InvalidValue

    ' 10. bad windows are rejected, never rounded
    csv = Series(600, 3600)
    e = Run(csv, "", 600, "2026-03-14", "2026-03-14 00:25:00", False, res)
    Check "step must divide duration", e = ScadaParse.ERR_BAD_REQUEST
    e = Run(csv, "", 600, "2026-03-14 00:05:00", "2026-03-14 00:35:00", False, res)
    Check "start must be aligned", e = ScadaParse.ERR_BAD_REQUEST
    e = Run(csv, "", 600, "2026-02-30", "", False, res)
    Check "impossible date rejected", e = ScadaParse.ERR_BAD_REQUEST

    SelfTestReport = "Passed: " & mPass & "  Failed: " & mFail & vbLf & mLog
End Function

Public Sub RunScadaSelfTests()
    Dim r As String
    r = SelfTestReport()
    MsgBox r, IIf(InStr(r, "FAIL") > 0, vbExclamation, vbInformation), "SCADA self-tests"
End Sub
