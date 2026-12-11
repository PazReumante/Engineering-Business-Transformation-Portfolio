Attribute VB_Name = "ScadaIO"
Option Explicit
' SCADA-02 - readers. Both return raw(1..rows, 1..cols) of text. The source file is
' only read: CSV through Open ... For Binary Access Read, XLSX through a read-only workbook.

Public Const MAX_COLS As Long = 60

' Splits one CSV line. Quotes may protect the delimiter; "" inside quotes is a quote.
Private Function SplitCsvLine(ByVal line As String, ByVal delim As String, ByRef out() As String) As Long
    Dim i As Long, ch As String, inQ As Boolean, cur As String, n As Long
    n = 0
    ReDim out(1 To MAX_COLS)
    For i = 1 To Len(line)
        ch = Mid$(line, i, 1)
        If inQ Then
            If ch = """" Then
                If i < Len(line) And Mid$(line, i + 1, 1) = """" Then
                    cur = cur & """": i = i + 1
                Else
                    inQ = False
                End If
            Else
                cur = cur & ch
            End If
        ElseIf ch = """" Then
            inQ = True
        ElseIf ch = delim Then
            n = n + 1
            If n <= MAX_COLS Then out(n) = cur
            cur = ""
        Else
            cur = cur & ch
        End If
    Next i
    n = n + 1
    If n <= MAX_COLS Then out(n) = cur
    If n > MAX_COLS Then n = MAX_COLS
    SplitCsvLine = n
End Function

Public Function LoadCsvText(ByVal text As String, ByRef raw() As String) As Long
    Dim lines() As String, nL As Long, i As Long, d As Long, delims As Variant
    Dim f() As String, nF As Long, srcs() As String, found As Boolean, delim As String
    Dim best As Long, c As Long, lim As Long
    If Left$(text, 3) = Chr$(239) & Chr$(187) & Chr$(191) Then text = Mid$(text, 4)   ' UTF-8 BOM
    text = Replace(Replace(text, vbCrLf, vbLf), vbCr, vbLf)
    lines = Split(text, vbLf)
    nL = UBound(lines) + 1
    If nL > 0 Then If lines(nL - 1) = "" Then nL = nL - 1      ' trailing newline
    If nL < 1 Then Err.Raise ERR_HEADER, "ScadaIO", "The file is empty."
    ' delimiter: first of , ; tab for which one of the first 50 lines holds a timestamp column
    delims = Array(",", ";", vbTab)
    delim = ","
    lim = nL: If lim > 50 Then lim = 50
    For d = 0 To 2
        For i = 0 To lim - 1
            nF = SplitCsvLine(lines(i), CStr(delims(d)), f)
            If ScadaFilter.SourcesInRow(f, nF, srcs) > 0 Then found = True: Exit For
        Next i
        If found Then delim = CStr(delims(d)): Exit For
    Next d
    ' width = widest of the first 50 lines (the header is among them); wider body rows are cut
    best = 1
    For i = 0 To lim - 1
        nF = SplitCsvLine(lines(i), delim, f)
        If nF > best Then best = nF
    Next i
    ReDim raw(1 To nL, 1 To best)
    For i = 0 To nL - 1
        nF = SplitCsvLine(lines(i), delim, f)
        If nF > best Then nF = best
        For c = 1 To nF: raw(i + 1, c) = f(c): Next c
    Next i
    LoadCsvText = nL
End Function

Public Function LoadCsvFile(ByVal path As String, ByRef raw() As String) As Long
    Dim fn As Integer, txt As String, n As Long
    If Dir(path) = "" Then Err.Raise ERR_IO, "ScadaIO", "File not found."
    fn = FreeFile
    Open path For Binary Access Read As #fn
    n = LOF(fn)
    If n > 0 Then txt = Input$(n, #fn)
    Close #fn
    LoadCsvFile = LoadCsvText(txt, raw)
End Function

Private Function P2(ByVal n As Long) As String
    P2 = Right$("0" & CStr(n), 2)
End Function

' Excel date/time cells arrive as Date; turn them into the text forms the contract accepts.
Private Function DateCellText(ByVal d As Date) As String
    Dim ms As Double, days As Double, msd As Double, dt As Date, t As String, fr As String
    ms = Round(CDbl(d) * 86400000#, 0)
    days = Int(ms / 86400000#)
    msd = ms - days * 86400000#
    t = P2(CLng(msd \ 3600000#)) & ":" & P2(CLng((msd \ 60000#) Mod 60)) & ":" & P2(CLng((msd \ 1000#) Mod 60))
    If msd Mod 1000# <> 0 Then fr = "." & Right$("00" & CStr(CLng(msd Mod 1000#)), 3) Else fr = ""
    If days = 0 Then
        DateCellText = t & fr                                    ' time-only cell
    Else
        dt = CDate(days)
        DateCellText = Right$("000" & CStr(Year(dt)), 4) & "-" & P2(Month(dt)) & "-" & P2(Day(dt))
        If msd <> 0 Then DateCellText = DateCellText & " " & t & fr
    End If
End Function

Public Function CellToText(ByVal v As Variant) As String
    Select Case VarType(v)
        Case vbEmpty, vbNull: CellToText = ""
        Case vbString: CellToText = v
        Case vbDate: CellToText = DateCellText(CDate(v))
        Case vbBoolean: CellToText = IIf(v, "TRUE", "FALSE")
        Case vbError: CellToText = "#ERROR"
        Case Else: CellToText = Trim$(Str$(CDbl(v)))             ' Str$ always uses "."
    End Select
End Function

' Reads one worksheet (name "" = first sheet) of an XLSX/XLS file, read-only, no links update.
Public Function LoadWorkbookSheet(ByVal path As String, ByVal sheetName As String, ByRef raw() As String) As Long
    Dim wb As Workbook, ws As Worksheet, v As Variant, r As Long, c As Long, nR As Long, nC As Long
    If Dir(path) = "" Then Err.Raise ERR_IO, "ScadaIO", "File not found."
    Set wb = Workbooks.Open(path, UpdateLinks:=0, ReadOnly:=True, AddToMru:=False)
    On Error GoTo Fail
    If sheetName = "" Then Set ws = wb.Worksheets(1) Else Set ws = wb.Worksheets(sheetName)
    v = ws.UsedRange.Value
    If Not IsArray(v) Then
        ReDim raw(1 To 1, 1 To 1)
        raw(1, 1) = CellToText(v)
        nR = 1
    Else
        nR = UBound(v, 1): nC = UBound(v, 2)
        If nC > MAX_COLS Then nC = MAX_COLS
        ReDim raw(1 To nR, 1 To nC)
        For r = 1 To nR
            For c = 1 To nC: raw(r, c) = CellToText(v(r, c)): Next c
        Next r
    End If
    wb.Close SaveChanges:=False
    LoadWorkbookSheet = nR
    Exit Function
Fail:
    Dim m As String: m = Err.Description
    On Error Resume Next
    wb.Close SaveChanges:=False
    On Error GoTo 0
    Err.Raise ERR_IO, "ScadaIO", "Could not read the workbook: " & m
End Function

Public Function SheetNames(ByVal path As String, ByRef names() As String) As Long
    Dim wb As Workbook, i As Long
    Set wb = Workbooks.Open(path, UpdateLinks:=0, ReadOnly:=True, AddToMru:=False)
    ReDim names(1 To wb.Worksheets.Count)
    For i = 1 To wb.Worksheets.Count: names(i) = wb.Worksheets(i).Name: Next i
    SheetNames = wb.Worksheets.Count
    wb.Close SaveChanges:=False
End Function
