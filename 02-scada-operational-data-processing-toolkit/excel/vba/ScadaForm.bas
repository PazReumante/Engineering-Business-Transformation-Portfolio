Attribute VB_Name = "ScadaForm"
Option Explicit
' SCADA-02 - logic behind the filter panel (sheet Filter, module ScadaPanel), shaped like the
' 2018 macro box: load the raw file, pick the interval in hours and/or minutes, accept.
' Filtering is the same as in ScadaMain (FilterTable and WriteOutput). This module keeps the
' loaded file in memory between one button and the next.

Private mRaw() As String
Private mPath As String
Private mLoaded As Boolean
Private mSheet As String

' True when this file (and sheet) is already loaded in memory.
Public Function IsLoaded(ByVal path As String, ByVal sheetName As String) As Boolean
    IsLoaded = mLoaded And (mPath = path) And (mSheet = sheetName)
End Function

Public Function PickFile() As String
    Dim p As Variant
#If Mac Then
    ' On a Mac the Windows file-type filter does not apply: every file is shown.
    p = Application.GetOpenFilename()
#Else
    p = Application.GetOpenFilename("Data files (*.csv;*.xlsx),*.csv;*.xlsx", , "Choose the raw SCADA export")
#End If
    If VarType(p) = vbBoolean Then PickFile = "" Else PickFile = CStr(p)
End Function

Public Function IsCsv(ByVal path As String) As Boolean
    IsCsv = (LCase$(Right$(path, 4)) = ".csv")
End Function

Public Function FileNameOf(ByVal p As String) As String
    Dim i As Long
    i = InStrRev(p, "/"): If InStrRev(p, "\") > i Then i = InStrRev(p, "\")
    FileNameOf = Mid$(p, i + 1)
End Function

' Sheets of an .xlsx file (0 for a .csv).
Public Function SheetsOf(ByVal path As String, ByRef names() As String) As Long
    If IsCsv(path) Then SheetsOf = 0 Else SheetsOf = ScadaIO.SheetNames(path, names)
End Function

Private Function IsTimeColumn(ByVal nm As String) As Boolean
    Select Case nm
        Case "timestamp", "datetime", "date_time", "fecha_hora", "date", "time", "fecha", "hora"
            IsTimeColumn = True
    End Select
End Function

' Leaves out text columns (for example a test-run name): the filter works on numeric
' variables, and a text column would mark every row as an invalid value.
Private Sub DropTextColumns(ByRef raw() As String, ByVal h As Long, ByRef skipped As String)
    Dim nR As Long, nC As Long, c As Long, r As Long, lim As Long, nk As Long, k As Long
    Dim keep() As Boolean, out() As String, s As String, nm As String, v As Double
    nR = UBound(raw, 1): nC = UBound(raw, 2)
    lim = h + 200: If lim > nR Then lim = nR
    ReDim keep(1 To nC)
    For c = 1 To nC
        keep(c) = True
        nm = LCase$(Trim$(raw(h, c)))
        If nm <> "" And Not IsTimeColumn(nm) Then
            For r = h + 1 To lim
                s = Trim$(raw(r, c))
                If s <> "" Then
                    If Not ParseNum(s, v) Then keep(c) = False: Exit For
                End If
            Next r
        End If
        If keep(c) Then
            nk = nk + 1
        Else
            If skipped <> "" Then skipped = skipped & ", "
            skipped = skipped & Trim$(raw(h, c))
        End If
    Next c
    If nk = nC Then Exit Sub
    ReDim out(1 To nR, 1 To nk)
    For r = 1 To nR
        k = 0
        For c = 1 To nC
            If keep(c) Then k = k + 1: out(r, k) = raw(r, c)
        Next c
    Next r
    raw = out
End Sub

' "Load file" button. Returns "" on success, or the reason it failed.
Public Function LoadFile(ByVal path As String, ByVal sheetName As String, ByRef srcs() As String, _
                              ByRef nSrc As Long, ByRef nRows As Long, ByRef skipped As String) As String
    Dim raw() As String, h As Long, ev As Boolean
    ev = Application.EnableEvents
    On Error GoTo Fail
    mLoaded = False
    skipped = ""
    Application.EnableEvents = False
    If IsCsv(path) Then
        ScadaIO.LoadCsvFile path, raw
    Else
        ScadaIO.LoadWorkbookSheet path, sheetName, raw
    End If
    h = ScadaFilter.FindHeader(raw, srcs, nSrc)
    DropTextColumns raw, h, skipped
    mRaw = raw
    mPath = path
    mSheet = sheetName
    nRows = UBound(mRaw, 1) - h
    mLoaded = True
    Application.EnableEvents = ev
    Exit Function
Fail:
    LoadFile = Err.Description
    Application.EnableEvents = ev
End Function

' Proposes a window: from 00:00 of the first day to 00:00 of the day after the last one.
Public Function FileRange(ByVal tsChoice As String, ByRef fromText As String, ByRef toText As String) As String
    Dim t As ScadaTable, r As Long, key As Double, lo As Double, hi As Double, hay As Boolean
    On Error GoTo Fail
    If Not mLoaded Then FileRange = "Load a file first.": Exit Function
    ScadaFilter.BuildTable mRaw, tsChoice, t
    For r = 1 To t.NRows
        If ScadaFilter.RowKey(t, r, key) Then
            If Not hay Then
                lo = key: hi = key: hay = True
            Else
                If key < lo Then lo = key
                If key > hi Then hi = key
            End If
        End If
    Next r
    If Not hay Then FileRange = "The file has no valid timestamps.": Exit Function
    fromText = KeyToText(Int(lo / US_PER_DAY) * US_PER_DAY)
    toText = KeyToText((Int(hi / US_PER_DAY) + 1) * US_PER_DAY)
    Exit Function
Fail:
    FileRange = Err.Description
End Function

' "Accept" button. Returns "" on success (and the summary in summary), or the reason it failed.
Public Function RunFilter(ByVal tsChoice As String, ByVal minutes As Long, ByVal fromText As String, _
                               ByVal toText As String, ByVal useRanges As Boolean, ByRef summary As String) As String
    Dim t As ScadaTable, res As ScadaResult, startKey As Double, durS As Long, outName As String
    Dim su As Boolean, ev As Boolean
    If Not mLoaded Then RunFilter = "Load a file first.": Exit Function
    If minutes < 1 Then RunFilter = "Choose an interval of at least 1 minute.": Exit Function
    su = Application.ScreenUpdating: ev = Application.EnableEvents
    On Error GoTo Fail
    Application.ScreenUpdating = False
    Application.EnableEvents = False
    ScadaMain.FilterTable mRaw, tsChoice, minutes * 60, fromText, toText, useRanges, t, res, startKey, durS
    outName = ScadaMain.WriteOutput(FileNameOf(mPath), t, res, startKey, durS, minutes * 60)
    Application.ScreenUpdating = su
    Application.EnableEvents = ev
    ThisWorkbook.Worksheets(outName).Activate
    summary = "Sheet '" & outName & "' created." & vbLf & _
        "Rows read: " & res.RowsRead & vbLf & _
        "Expected marks: " & res.Expected & vbLf & _
        "Marks with data: " & (res.Ok + res.InvalidValue) & " (ok " & res.Ok & ", invalid value " & res.InvalidValue & ")" & vbLf & _
        "Missing: " & res.Missing & "   Conflict: " & res.Conflict
    Exit Function
Fail:
    RunFilter = Err.Description
    Application.ScreenUpdating = su
    Application.EnableEvents = ev
End Function
