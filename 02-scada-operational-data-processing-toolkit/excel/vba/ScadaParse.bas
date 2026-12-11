Attribute VB_Name = "ScadaParse"
Option Explicit
' SCADA-02 - strict parsing helpers (docs/temporal-contract.md sections 3 and 4.1).
' No locale-dependent conversions (no CDate/CDbl on text), no Windows API, no ActiveX.
' A timestamp is a "key": whole days since 1899-12-30 * 86 400 000 000 + microseconds.
' Keys stay below 2^53, so equality between keys is exact.

Public Const US_PER_DAY As Double = 86400000000#
Public Const US_PER_SEC As Double = 1000000#
Public Const SENTINEL_VALUE As Double = -9999#

Public Const ERR_HEADER As Long = vbObjectError + 1001
Public Const ERR_AMBIGUOUS As Long = vbObjectError + 1002
Public Const ERR_BAD_REQUEST As Long = vbObjectError + 1003
Public Const ERR_IO As Long = vbObjectError + 1004

Private Function AllDigits(ByVal s As String, ByVal minLen As Long, ByVal maxLen As Long) As Boolean
    Dim i As Long
    If Len(s) < minLen Or Len(s) > maxLen Then Exit Function
    For i = 1 To Len(s)
        If Mid$(s, i, 1) < "0" Or Mid$(s, i, 1) > "9" Then Exit Function
    Next i
    AllDigits = True
End Function

Private Function CountChar(ByVal s As String, ByVal ch As String) As Long
    CountChar = Len(s) - Len(Replace(s, ch, ""))
End Function

Private Function SerialOf(ByVal y As Long, ByVal m As Long, ByVal d As Long, ByRef serial As Double) As Boolean
    Dim dt As Date
    If m < 1 Or m > 12 Or d < 1 Or d > 31 Or y < 1900 Then Exit Function
    dt = DateSerial(y, m, d)
    If Year(dt) <> y Or Month(dt) <> m Or Day(dt) <> d Then Exit Function   ' e.g. 2026-02-30
    serial = CDbl(dt)
    SerialOf = True
End Function

' YYYY-MM-DD or DD/MM/YYYY (day first). Anything else is invalid; nothing is guessed.
Public Function ParseDatePart(ByVal s As String, ByRef serial As Double) As Boolean
    Dim p() As String
    s = Trim$(s)
    If InStr(s, "-") > 0 And InStr(s, "/") = 0 Then
        p = Split(s, "-")
        If UBound(p) <> 2 Then Exit Function
        If Not (AllDigits(p(0), 4, 4) And AllDigits(p(1), 1, 2) And AllDigits(p(2), 1, 2)) Then Exit Function
        ParseDatePart = SerialOf(CLng(p(0)), CLng(p(1)), CLng(p(2)), serial)
    ElseIf InStr(s, "/") > 0 And InStr(s, "-") = 0 Then
        p = Split(s, "/")
        If UBound(p) <> 2 Then Exit Function
        If Not (AllDigits(p(0), 1, 2) And AllDigits(p(1), 1, 2) And AllDigits(p(2), 4, 4)) Then Exit Function
        ParseDatePart = SerialOf(CLng(p(2)), CLng(p(1)), CLng(p(0)), serial)
    End If
End Function

' HH:MM:SS or HH:MM:SS.f (1-6 fraction digits). "24:00:00" and "HH:MM" are invalid.
Public Function ParseTimePart(ByVal s As String, ByRef us As Double) As Boolean
    Dim p() As String, sec() As String
    Dim h As Long, mi As Long, se As Long, fr As String
    s = Trim$(s)
    p = Split(s, ":")
    If UBound(p) <> 2 Then Exit Function
    If Not (AllDigits(p(0), 1, 2) And AllDigits(p(1), 1, 2)) Then Exit Function
    fr = ""
    If InStr(p(2), ".") > 0 Then
        sec = Split(p(2), ".")
        If UBound(sec) <> 1 Then Exit Function
        If Not AllDigits(sec(0), 1, 2) Or Not AllDigits(sec(1), 1, 6) Then Exit Function
        fr = sec(1)
        se = CLng(sec(0))
    Else
        If Not AllDigits(p(2), 1, 2) Then Exit Function
        se = CLng(p(2))
    End If
    h = CLng(p(0)): mi = CLng(p(1))
    If h > 23 Or mi > 59 Or se > 59 Then Exit Function
    If Len(fr) > 0 Then fr = fr & String$(6 - Len(fr), "0") Else fr = "000000"
    us = (h * 3600# + mi * 60# + se) * US_PER_SEC + CDbl(CLng(fr))
    ParseTimePart = True
End Function

' Single-column timestamp: date + (one space | one "T") + time.
Public Function ParseTimestamp(ByVal s As String, ByRef key As Double) As Boolean
    Dim seps As Variant, i As Long, parts() As String
    Dim ds As Double, us As Double
    s = Trim$(s)
    seps = Array(" ", "T")
    For i = 0 To 1
        If CountChar(s, CStr(seps(i))) = 1 Then
            parts = Split(s, CStr(seps(i)))
            If ParseDatePart(parts(0), ds) And ParseTimePart(parts(1), us) Then
                key = ds * US_PER_DAY + us
                ParseTimestamp = True
                Exit Function
            End If
        End If
    Next i
End Function

Public Function ParseDateTimePair(ByVal d As String, ByVal t As String, ByRef key As Double) As Boolean
    Dim ds As Double, us As Double
    If ParseDatePart(d, ds) And ParseTimePart(t, us) Then
        key = ds * US_PER_DAY + us
        ParseDateTimePair = True
    End If
End Function

' User-typed window bound: a full timestamp or a bare date (= 00:00:00).
Public Function ParseUserBound(ByVal s As String, ByRef key As Double) As Boolean
    Dim ds As Double
    If ParseTimestamp(s, key) Then
        ParseUserBound = True
    ElseIf ParseDatePart(s, ds) Then
        key = ds * US_PER_DAY
        ParseUserBound = True
    End If
End Function

' Strict decimal: [+-]digits[.digits] or .digits, optional exponent. No NaN/inf, no locale.
Public Function ParseNum(ByVal s As String, ByRef v As Double) As Boolean
    Dim i As Long, n As Long, c As String, nd As Long, st As Long
    s = Trim$(s)
    n = Len(s)
    If n = 0 Then Exit Function
    i = 1
    c = Mid$(s, i, 1)
    If c = "+" Or c = "-" Then i = i + 1
    st = i
    Do While i <= n
        c = Mid$(s, i, 1)
        If c < "0" Or c > "9" Then Exit Do
        nd = nd + 1: i = i + 1
    Loop
    If i <= n And Mid$(s, i, 1) = "." Then
        i = i + 1
        Do While i <= n
            c = Mid$(s, i, 1)
            If c < "0" Or c > "9" Then Exit Do
            nd = nd + 1: i = i + 1
        Loop
    End If
    If nd = 0 Then Exit Function
    If i <= n Then
        c = Mid$(s, i, 1)
        If c <> "e" And c <> "E" Then Exit Function
        i = i + 1
        If i <= n Then
            c = Mid$(s, i, 1)
            If c = "+" Or c = "-" Then i = i + 1
        End If
        If i > n Then Exit Function
        Do While i <= n
            c = Mid$(s, i, 1)
            If c < "0" Or c > "9" Then Exit Function
            i = i + 1
        Loop
    End If
    On Error GoTo Overflow
    v = Val(s)                       ' Val always uses "." and ignores the regional settings
    ParseNum = True
    Exit Function
Overflow:
    ParseNum = False
End Function

Public Function KeyToSerial(ByVal key As Double) As Double
    Dim days As Double
    days = Int(key / US_PER_DAY)
    KeyToSerial = days + (key - days * US_PER_DAY) / US_PER_DAY
End Function

Private Function Pad(ByVal n As Long, ByVal w As Long) As String
    Pad = Right$(String$(w, "0") & CStr(n), w)
End Function

Public Function KeyToText(ByVal key As Double) As String
    Dim days As Double, sod As Double, dt As Date
    days = Int(key / US_PER_DAY)
    sod = Int((key - days * US_PER_DAY) / US_PER_SEC)
    dt = CDate(days)
    KeyToText = Pad(Year(dt), 4) & "-" & Pad(Month(dt), 2) & "-" & Pad(Day(dt), 2) & " " & _
        Pad(CLng(sod \ 3600), 2) & ":" & Pad(CLng((sod \ 60) Mod 60), 2) & ":" & Pad(CLng(sod Mod 60), 2)
End Function
