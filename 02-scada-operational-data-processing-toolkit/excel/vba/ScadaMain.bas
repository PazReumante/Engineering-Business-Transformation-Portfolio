Attribute VB_Name = "ScadaMain"
Option Explicit
' SCADA-02 - entry point: Alt+F8 -> RunScadaFilter.
' Reads a CSV/XLSX of synthetic SCADA data, keeps ONLY the rows whose timestamp equals a
' mark (every 10 / 60 / N minutes) and writes them to a NEW sheet. The source is never modified.

Private mValCols() As Long
Private mNVal As Long

Private Type AppState
    ScreenUpdating As Boolean
    Calculation As Long
    EnableEvents As Boolean
    DisplayAlerts As Boolean
    StatusBar As Variant
    Saved As Boolean
End Type

Private Sub SaveAppState(ByRef s As AppState)
    s.ScreenUpdating = Application.ScreenUpdating
    s.Calculation = Application.Calculation
    s.EnableEvents = Application.EnableEvents
    s.DisplayAlerts = Application.DisplayAlerts
    s.StatusBar = Application.StatusBar
    s.Saved = True
End Sub

Private Sub RestoreAppState(ByRef s As AppState)
    If Not s.Saved Then Exit Sub
    On Error Resume Next
    Application.ScreenUpdating = s.ScreenUpdating
    Application.Calculation = s.Calculation
    Application.EnableEvents = s.EnableEvents
    Application.DisplayAlerts = s.DisplayAlerts
    Application.StatusBar = s.StatusBar
End Sub

' Plausible ranges of the synthetic RO plant (docs/data-dictionary.md). Returns False if unknown.
Public Function DictionaryRange(ByVal col As String, ByRef lo As Double, ByRef hi As Double) As Boolean
    DictionaryRange = True
    Select Case LCase$(Trim$(col))
        Case "feed_flow_m3h": lo = 0: hi = 200
        Case "permeate_flow_m3h": lo = 0: hi = 150
        Case "concentrate_flow_m3h": lo = 0: hi = 100
        Case "feed_pressure_bar", "concentrate_pressure_bar": lo = 0: hi = 25
        Case "dp_membrane_bar": lo = 0: hi = 5
        Case "feed_conductivity_uscm": lo = 200: hi = 5000
        Case "permeate_conductivity_uscm": lo = 1: hi = 300
        Case "feed_temperature_c": lo = 5: hi = 35
        Case "feed_ph": lo = 5.5: hi = 9
        Case "permeate_tank_level_pct", "recovery_pct": lo = 0: hi = 100
        Case "hp_pump_current_a": lo = 0: hi = 160
        Case Else: DictionaryRange = False
    End Select
End Function

' Value columns = every column except the timestamp source and the "injected" edge-case tag.
Public Function PickValueColumns(ByRef t As ScadaTable, ByRef vc() As Long) As Long
    Dim c As Long, n As Long, nm As String
    ReDim vc(1 To t.NCols)
    For c = 1 To t.NCols
        nm = LCase$(t.Hdr(c))
        If c <> t.Ts1 And c <> t.Ts2 And nm <> "injected" And nm <> "" Then n = n + 1: vc(n) = c
    Next c
    PickValueColumns = n
End Function

' Full non-interactive pipeline; used by the macro and by the self-tests.
' startText/endText: "" = first valid row's day 00:00 / start + 24 h.  stepS in seconds.
Public Sub FilterTable(ByRef raw() As String, ByVal tsChoice As String, ByVal stepS As Long, _
                       ByVal startText As String, ByVal endText As String, ByVal useRanges As Boolean, _
                       ByRef t As ScadaTable, ByRef res As ScadaResult, ByRef startKey As Double, ByRef durS As Long)
    Dim vc() As Long, nv As Long, j As Long, hasRng() As Boolean, lo() As Double, hi() As Double
    Dim endKey As Double, first As Double, secs As Double
    ScadaFilter.BuildTable raw, tsChoice, t
    If startText = "" Then
        If Not ScadaFilter.FirstValidKey(t, first) Then Err.Raise ERR_BAD_REQUEST, "ScadaMain", "No valid timestamp in the file; type a start."
        startKey = Int(first / US_PER_DAY) * US_PER_DAY
    ElseIf Not ParseUserBound(startText, startKey) Then
        Err.Raise ERR_BAD_REQUEST, "ScadaMain", "Start is not a valid date/time (YYYY-MM-DD [HH:MM:SS] or DD/MM/YYYY)."
    End If
    If endText = "" Then
        durS = 86400
    Else
        If Not ParseUserBound(endText, endKey) Then Err.Raise ERR_BAD_REQUEST, "ScadaMain", "End is not a valid date/time."
        secs = (endKey - startKey) / US_PER_SEC
        If secs <= 0 Or secs <> Int(secs) Or secs > 31# * 86400 Then Err.Raise ERR_BAD_REQUEST, "ScadaMain", "End must be after start (whole seconds, at most 31 days)."
        durS = CLng(secs)
    End If
    nv = PickValueColumns(t, vc)
    If nv < 1 Then Err.Raise ERR_BAD_REQUEST, "ScadaMain", "The file has no value columns."
    ReDim hasRng(1 To nv): ReDim lo(1 To nv): ReDim hi(1 To nv)
    If useRanges Then
        For j = 1 To nv: hasRng(j) = DictionaryRange(t.Hdr(vc(j)), lo(j), hi(j)): Next j
    End If
    ScadaFilter.SelectExact t, vc, nv, hasRng, lo, hi, startKey, durS, stepS, res
    ' keep the value columns for the writer
    mValCols = vc
    mNVal = nv
End Sub


Private Function UniqueSheetName() As String
    Dim base As String, nm As String, k As Long, ws As Worksheet, taken As Boolean
    base = "scada_filter_" & Format$(Now, "yyyymmdd_hhnnss")
    nm = base: k = 1
    Do
        taken = False
        For Each ws In ThisWorkbook.Worksheets
            If LCase$(ws.Name) = LCase$(nm) Then taken = True
        Next ws
        If Not taken Then Exit Do
        k = k + 1: nm = base & "_" & k
    Loop
    UniqueSheetName = nm
End Function

Private Function SafeText(ByVal s As String) As String
    If Len(s) > 0 Then
        If InStr("=+-@", Left$(s, 1)) > 0 Then
            Dim d As Double
            If Not ParseNum(s, d) Then SafeText = "'" & s: Exit Function
        End If
    End If
    SafeText = s
End Function

' Writes the summary and the filtered marks to a NEW sheet of this workbook.
Public Function WriteOutput(ByVal srcName As String, ByRef t As ScadaTable, ByRef res As ScadaResult, _
                            ByVal startKey As Double, ByVal durS As Long, ByVal stepS As Long) As String
    Dim ws As Worksheet, out() As Variant, k As Long, j As Long, nc As Long, v As Double
    Dim hdrRow As Long, retained As Long
    Set ws = ThisWorkbook.Worksheets.Add(After:=ThisWorkbook.Worksheets(ThisWorkbook.Worksheets.Count))
    ws.Name = UniqueSheetName()
    retained = res.Ok + res.InvalidValue
    ws.Range("A1").Value = "SCADA exact-mark filter - synthetic demo data"
    ws.Range("A1").Font.Bold = True
    ws.Range("A3:B3").Value = Array("source file", srcName)
    ws.Range("A4:B4").Value = Array("timestamp source", t.TsLabel)
    ws.Range("A5:B5").Value = Array("step (s)", stepS)
    ws.Range("A6:B6").Value = Array("window start (included)", ScadaParse.KeyToText(startKey))
    ws.Range("A7:B7").Value = Array("window end (excluded)", ScadaParse.KeyToText(startKey + durS * US_PER_SEC))
    ws.Range("A8:B8").Value = Array("rows read", res.RowsRead)
    ws.Range("A9:B9").Value = Array("rows discarded: invalid timestamp", res.InvalidTimestamp)
    ws.Range("A10:B10").Value = Array("rows outside the window", res.OutOfWindow)
    ws.Range("A11:B11").Value = Array("marks expected", res.Expected)
    ws.Range("A12:B12").Value = Array("marks retained (row found)", retained)
    ws.Range("A13:B13").Value = Array("  of which ok", res.Ok)
    ws.Range("A14:B14").Value = Array("  of which invalid_value", res.InvalidValue)
    ws.Range("A15:B15").Value = Array("marks missing", res.Missing)
    ws.Range("A16:B16").Value = Array("marks in conflict", res.Conflict)
    ws.Range("A17:B17").Value = Array("identical duplicates collapsed", res.DuplicatesCollapsed)
    ws.Range("A18:B18").Value = Array("check expected = ok + missing + conflict + invalid_value", _
        IIf(res.Expected = res.Ok + res.Missing + res.Conflict + res.InvalidValue, "OK", "FAIL"))
    ws.Range("A3:A18").Font.Bold = True
    hdrRow = 20
    nc = 3 + res.NVal
    ReDim out(1 To res.NMarks + 1, 1 To nc)
    out(1, 1) = "mark": out(1, 2) = "status"
    For j = 1 To res.NVal: out(1, 2 + j) = t.Hdr(mValCols(j)): Next j
    out(1, nc) = "invalid_columns"
    For k = 1 To res.NMarks
        out(k + 1, 1) = ScadaParse.KeyToSerial(startKey + (k - 1) * stepS * US_PER_SEC)
        out(k + 1, 2) = res.Status(k)
        For j = 1 To res.NVal
            If res.Values(k, j) <> "" Then
                If ParseNum(res.Values(k, j), v) Then out(k + 1, 2 + j) = v Else out(k + 1, 2 + j) = SafeText(res.Values(k, j))
            End If
        Next j
        out(k + 1, nc) = res.BadCols(k)
    Next k
    ws.Range(ws.Cells(hdrRow, 1), ws.Cells(hdrRow + res.NMarks, nc)).Value = out
    ws.Range(ws.Cells(hdrRow + 1, 1), ws.Cells(hdrRow + res.NMarks, 1)).NumberFormat = "yyyy-mm-dd hh:mm:ss"
    ws.Range(ws.Cells(hdrRow, 1), ws.Cells(hdrRow, nc)).Font.Bold = True
    ws.Columns("A").ColumnWidth = 44
    ws.Columns("B").ColumnWidth = 20
    WriteOutput = ws.Name
End Function

Private Function Ask(ByVal prompt As String, ByVal dflt As String, ByRef cancelled As Boolean) As String
    Dim s As String
    s = InputBox(prompt, "SCADA filter", dflt)
    If StrPtr(s) = 0 Then cancelled = True       ' Cancel returns a null string pointer
    Ask = Trim$(s)
End Function

Private Function BaseName(ByVal p As String) As String
    Dim i As Long
    i = InStrRev(p, "/"): If InStrRev(p, "\") > i Then i = InStrRev(p, "\")
    BaseName = Mid$(p, i + 1)
End Function

Public Sub RunScadaFilter()
    Dim st As AppState, errMsg As String, path As Variant, raw() As String
    Dim t As ScadaTable, res As ScadaResult, startKey As Double, durS As Long
    Dim srcs() As String, nSrc As Long, choice As String, ans As String, cancelled As Boolean
    Dim stepS As Long, stepMin As String, sheetName As String, names() As String, nm As Long
    Dim isCsv As Boolean, i As Long, useRanges As Boolean, outName As String, a As String, e As String, p As String

    On Error GoTo Fail
    SaveAppState st
    path = Application.GetOpenFilename("Data files (*.csv;*.xlsx),*.csv;*.xlsx", , "Select a SCADA CSV or XLSX file")
    If VarType(path) = vbBoolean Then GoTo Cleanup            ' cancelled
    p = CStr(path)
    isCsv = (LCase$(Right$(p, 4)) = ".csv")
    Application.EnableEvents = False
    If isCsv Then
        ScadaIO.LoadCsvFile p, raw
    Else
        sheetName = ""
        nm = ScadaIO.SheetNames(p, names)
        If nm > 1 Then
            ans = ""
            For i = 1 To nm: ans = ans & i & " = " & names(i) & vbLf: Next i
            ans = Ask("Sheets in the file:" & vbLf & ans & "Number of the sheet to read:", "1", cancelled)
            If cancelled Then GoTo Cleanup
            If Not IsNumeric(ans) Then Err.Raise ERR_BAD_REQUEST, "ScadaMain", "Not a sheet number."
            If CLng(ans) < 1 Or CLng(ans) > nm Then Err.Raise ERR_BAD_REQUEST, "ScadaMain", "Sheet number out of range."
            sheetName = names(CLng(ans))
        End If
        ScadaIO.LoadWorkbookSheet p, sheetName, raw
    End If
    Application.ScreenUpdating = False

    ' timestamp column: automatic when only one candidate, manual choice when several
    ScadaFilter.FindHeader raw, srcs, nSrc
    choice = ""
    If nSrc > 1 Then
        ans = ""
        For i = 1 To nSrc: ans = ans & i & " = " & srcs(i) & vbLf: Next i
        ans = Ask("Several timestamp columns were found:" & vbLf & ans & "Number of the one to use:", "1", cancelled)
        If cancelled Then GoTo Cleanup
        If Not IsNumeric(ans) Then Err.Raise ERR_BAD_REQUEST, "ScadaMain", "Not a column number."
        If CLng(ans) < 1 Or CLng(ans) > nSrc Then Err.Raise ERR_BAD_REQUEST, "ScadaMain", "Column number out of range."
        choice = srcs(CLng(ans))
    End If

    stepMin = Ask("Interval in minutes: 10, 60 or another whole number of minutes.", "10", cancelled)
    If cancelled Then GoTo Cleanup
    If Not IsNumeric(stepMin) Then Err.Raise ERR_BAD_REQUEST, "ScadaMain", "The interval must be a number of minutes."
    If Val(stepMin) < 1 Or Val(stepMin) <> Int(Val(stepMin)) Then Err.Raise ERR_BAD_REQUEST, "ScadaMain", "The interval must be a whole number of minutes (1 or more)."
    stepS = CLng(Val(stepMin)) * 60

    a = Ask("Optional range START (YYYY-MM-DD or YYYY-MM-DD HH:MM:SS). Empty = 00:00 of the first day in the file.", "", cancelled)
    If cancelled Then GoTo Cleanup
    e = Ask("Optional range END, excluded. Empty = start + 24 h.", "", cancelled)
    If cancelled Then GoTo Cleanup
    ans = Ask("Flag values outside the plausible ranges of the data dictionary? (y/n)", "y", cancelled)
    If cancelled Then GoTo Cleanup
    useRanges = (LCase$(Left$(ans, 1)) = "y")

    FilterTable raw, choice, stepS, a, e, useRanges, t, res, startKey, durS
    outName = WriteOutput(BaseName(p), t, res, startKey, durS, stepS)
    Application.ScreenUpdating = True
    ThisWorkbook.Worksheets(outName).Activate
    MsgBox "Sheet '" & outName & "' created." & vbLf & _
        "Rows read: " & res.RowsRead & vbLf & _
        "Marks expected: " & res.Expected & vbLf & _
        "Retained: " & (res.Ok + res.InvalidValue) & " (ok " & res.Ok & ", invalid_value " & res.InvalidValue & ")" & vbLf & _
        "Missing: " & res.Missing & "   Conflict: " & res.Conflict, vbInformation, "SCADA filter"

Cleanup:
    RestoreAppState st
    If errMsg <> "" Then MsgBox "The filter stopped: " & errMsg & vbLf & "The source file was not modified.", vbExclamation, "SCADA filter"
    Exit Sub
Fail:
    errMsg = Err.Description
    Resume Cleanup
End Sub
