Attribute VB_Name = "ScadaPanel"
Option Explicit
' SCADA-02 - buttons of the Filter sheet: "Load file" (PanelLoadFile) and "Accept"
' (PanelAccept). Panel cells: B5 file, B6 sheet, B7 timestamp column, B10 hours,
' B11 minutes, B14 from, B15 to, B16 flag out-of-range values (Yes/No), B18 status.
' H5 keeps the full path of the file and H7 how many timestamp columns it has.

Private Const PANEL_SHEET As String = "Filter"

Private Function Panel() As Worksheet
    Set Panel = ThisWorkbook.Worksheets(PANEL_SHEET)
End Function

Private Sub SetStatus(ByVal message As String)
    Panel.Range("B18").Value = message
End Sub

Private Sub ListInCell(ByVal target As Range, ByVal items As String)
    On Error Resume Next
    target.Validation.Delete
    If items <> "" Then target.Validation.Add Type:=xlValidateList, AlertStyle:=xlValidAlertStop, Formula1:=items
    On Error GoTo 0
End Sub

Private Function DateText(ByVal v As Variant) As String
    If VarType(v) = vbDate Then
        DateText = Format$(v, "yyyy-mm-dd hh:nn:ss")
    Else
        DateText = Trim$(CStr(v))
    End If
End Function

Private Function ChosenColumn() As String
    If Val(Panel.Range("H7").Value) > 1 Then ChosenColumn = Trim$(CStr(Panel.Range("B7").Value))
End Function

Private Function ChosenSheet() As String
    If Not ScadaForm.IsCsv(CStr(Panel.Range("H5").Value)) Then ChosenSheet = Trim$(CStr(Panel.Range("B6").Value))
End Function

' Loads the file in H5. proposeWindow: fills From and To with the days of the file.
Private Function LoadSelected(ByVal proposeWindow As Boolean) As Boolean
    Dim srcs() As String, nSrc As Long, nRows As Long, skipped As String, e As String
    Dim i As Long, items As String, d As String, h As String, ws As Worksheet
    Set ws = Panel
    SetStatus "Loading the file..."
    e = ScadaForm.LoadFile(CStr(ws.Range("H5").Value), ChosenSheet(), srcs, nSrc, nRows, skipped)
    If e <> "" Then SetStatus "Could not load the file: " & e: Exit Function
    For i = 1 To nSrc
        If i > 1 Then items = items & ","
        items = items & srcs(i)
    Next i
    ListInCell ws.Range("B7"), items
    ws.Range("H7").Value = nSrc
    If nSrc > 0 Then ws.Range("B7").Value = srcs(1)
    If proposeWindow Then
        If ScadaForm.FileRange(ChosenColumn(), d, h) = "" Then
            ws.Range("B14").Value = d
            ws.Range("B15").Value = h
        End If
    End If
    e = "File loaded: " & Format$(nRows, "#,##0") & " rows."
    If skipped <> "" Then e = e & " Text columns left out: " & skipped & "."
    SetStatus e & " Choose the interval and press Accept."
    LoadSelected = True
End Function

Public Sub PanelLoadFile()
    Dim p As String, names() As String, n As Long, i As Long, items As String, ws As Worksheet
    Set ws = Panel
    p = ScadaForm.PickFile()
    If p = "" Then Exit Sub
    ws.Range("H5").Value = p
    ws.Range("B5").Value = ScadaForm.FileNameOf(p)
    n = ScadaForm.SheetsOf(p, names)
    For i = 1 To n
        If i > 1 Then items = items & ","
        items = items & names(i)
    Next i
    ListInCell ws.Range("B6"), items
    If n > 0 Then ws.Range("B6").Value = names(1) Else ws.Range("B6").Value = "(CSV file)"
    LoadSelected True
End Sub

Public Sub PanelAccept()
    Dim ws As Worksheet, minutes As Long, summary As String, e As String
    Set ws = Panel
    If CStr(ws.Range("H5").Value) = "" Then SetStatus "Press Load file first.": Exit Sub
    If Not ScadaForm.IsLoaded(CStr(ws.Range("H5").Value), ChosenSheet()) Then
        If Not LoadSelected(Trim$(CStr(ws.Range("B14").Value)) = "") Then Exit Sub
    End If
    minutes = CLng(Val(ws.Range("B10").Value)) * 60 + CLng(Val(ws.Range("B11").Value))
    If minutes < 1 Then SetStatus "Choose an interval of at least 1 minute.": Exit Sub
    If (1440 Mod minutes) <> 0 And (minutes Mod 1440) <> 0 Then
        SetStatus "The interval must split the day into equal parts (for example 10, 15 or 30 minutes, or 1, 2 or 6 hours)."
        Exit Sub
    End If
    SetStatus "Filtering..."
    e = ScadaForm.RunFilter(ChosenColumn(), minutes, DateText(ws.Range("B14").Value), _
        DateText(ws.Range("B15").Value), (LCase$(Left$(CStr(ws.Range("B16").Value), 1)) = "y"), summary)
    If e <> "" Then
        SetStatus "The filter stopped: " & e & " The original file was not changed."
        ws.Activate
        Exit Sub
    End If
    SetStatus Replace(summary, vbLf, " ")
    MsgBox summary, vbInformation, "SCADA filter"
End Sub
