Attribute VB_Name = "KpiCarga"
Option Explicit
' BPA-04 - "Cargar datos" button. Reads a CSV in long format, one row per contract and KPI,
' and writes period, numerator, denominator and source into the matching row of Maestra.
' A row without figures carries the reason in its source, which replaces Maestra's.
' Columns are found by their header, in English (kpi_long.csv) or in Spanish (Maestra).
' A row whose contract and KPI are not in Maestra is skipped and counted; so is a row whose
' figures are not numbers. An empty numerator and denominator clear the row's figures.
' Numbers use a dot as decimal separator, whatever the language of Excel.

Private Const MASTER As String = "Maestra"
Private Const DASHBOARD As String = "Dashboard"
Private Const STATUS_CELL As String = "A3"
Private Const FIRST_ROW As Long = 4

Public Sub CargarDatos()
    Dim p As Variant, summary As String
#If Mac Then
    ' On a Mac the Windows file-type filter does not apply: every file is shown.
    p = Application.GetOpenFilename()
#Else
    p = Application.GetOpenFilename("CSV (*.csv),*.csv", , "Elija el archivo de datos del mes")
#End If
    If VarType(p) = vbBoolean Then Exit Sub
    summary = LoadFile(CStr(p))
    ThisWorkbook.Worksheets(DASHBOARD).Range(STATUS_CELL).Value = summary
    MsgBox summary, vbInformation, "Cargar datos"
End Sub

Public Function LoadFile(ByVal path As String) As String
    Dim lines() As String, header() As String, fields() As String
    Dim cContract As Long, cKpi As Long, cPeriod As Long, cNum As Long, cDen As Long, cSource As Long
    Dim ws As Worksheet, i As Long, r As Long, need As Long
    Dim loaded As Long, skipped As Long, invalid As Long
    Dim calcMode As Long, changed As Boolean
    On Error GoTo Fail
    lines = Split(Replace(Replace(ReadText(path), vbCrLf, vbLf), vbCr, vbLf), vbLf)
    If UBound(lines) < 0 Then
        LoadFile = "No se cargó nada: el archivo está vacío."
        Exit Function
    End If
    header = SplitCsv(lines(0))
    cContract = FindColumn(header, "contract|contrato")
    cKpi = FindColumn(header, "kpi|codigo kpi|código kpi")
    cPeriod = FindColumn(header, "period|periodo|período")
    cNum = FindColumn(header, "numerator|numerador")
    cDen = FindColumn(header, "denominator|denominador")
    ' The Spanish source goes first: kpi_long.csv has both "source" and "source_es".
    cSource = FindColumn(header, "source_es|fuente")
    If cSource < 0 Then cSource = FindColumn(header, "source")
    If cContract < 0 Or cKpi < 0 Or cNum < 0 Or cDen < 0 Then
        LoadFile = "No se cargó nada: faltan las columnas de contrato, KPI, numerador o denominador."
        Exit Function
    End If
    need = cContract
    If cKpi > need Then need = cKpi
    If cNum > need Then need = cNum
    If cDen > need Then need = cDen
    Set ws = ThisWorkbook.Worksheets(MASTER)
    calcMode = Application.Calculation
    changed = True
    Application.ScreenUpdating = False
    Application.Calculation = xlCalculationManual
    For i = 1 To UBound(lines)
        If Trim$(lines(i)) <> "" Then
            fields = SplitCsv(lines(i))
            If UBound(fields) < need Then
                invalid = invalid + 1
            Else
                r = FindRow(ws, Trim$(fields(cContract)), Trim$(fields(cKpi)))
                If r = 0 Then
                    skipped = skipped + 1
                ElseIf Not FiguresValid(fields(cNum), fields(cDen)) Then
                    invalid = invalid + 1
                Else
                    WriteNumber ws.Cells(r, 4), fields(cNum)
                    WriteNumber ws.Cells(r, 5), fields(cDen)
                    If cPeriod >= 0 And cPeriod <= UBound(fields) Then
                        ws.Cells(r, 3).NumberFormat = "@"
                        ws.Cells(r, 3).Value = Trim$(fields(cPeriod))
                    End If
                    If cSource >= 0 And cSource <= UBound(fields) Then ws.Cells(r, 6).Value = Trim$(fields(cSource))
                    loaded = loaded + 1
                End If
            End If
        End If
    Next i
    Application.Calculation = calcMode
    Application.CalculateFull
    Application.ScreenUpdating = True
    LoadFile = "Última carga: " & Format$(Now, "yyyy-mm-dd hh:nn") & ". " & loaded & " filas cargadas, " & _
               skipped & " sin contrato o KPI en la maestra, " & invalid & " con cifras no válidas."
    Exit Function
Fail:
    If changed Then Application.Calculation = calcMode
    Application.ScreenUpdating = True
    LoadFile = "No se pudo cargar el archivo: " & Err.Description
End Function

Public Function SplitCsv(ByVal line As String) As String()
    ' Splits one CSV line on commas, honouring double quotes ("" inside quotes is one quote).
    Dim out() As String, n As Long, i As Long, ch As String, cur As String, quoted As Boolean
    ReDim out(0 To 0)
    i = 1
    Do While i <= Len(line)
        ch = Mid$(line, i, 1)
        If quoted Then
            If ch = """" Then
                If Mid$(line, i + 1, 1) = """" Then
                    cur = cur & """"
                    i = i + 1
                Else
                    quoted = False
                End If
            Else
                cur = cur & ch
            End If
        ElseIf ch = """" Then
            quoted = True
        ElseIf ch = "," Then
            out(n) = cur
            cur = ""
            n = n + 1
            ReDim Preserve out(0 To n)
        Else
            cur = cur & ch
        End If
        i = i + 1
    Loop
    out(n) = cur
    SplitCsv = out
End Function

Public Function IsNumberText(ByVal s As String) As Boolean
    ' True for an empty text or a plain decimal number such as 12, -3 or 1130150.5.
    Dim t As String, i As Long, ch As String, digits As Long, dots As Long
    t = Trim$(s)
    If t = "" Then
        IsNumberText = True
        Exit Function
    End If
    For i = 1 To Len(t)
        ch = Mid$(t, i, 1)
        If ch >= "0" And ch <= "9" Then
            digits = digits + 1
        ElseIf ch = "." Then
            dots = dots + 1
        ElseIf Not (ch = "-" And i = 1) Then
            Exit Function
        End If
    Next i
    IsNumberText = (digits > 0 And dots <= 1)
End Function

Private Function FiguresValid(ByVal num As String, ByVal den As String) As Boolean
    ' Both empty, or both numbers with a denominator that is not zero.
    If Not (IsNumberText(num) And IsNumberText(den)) Then Exit Function
    If Trim$(num) = "" Or Trim$(den) = "" Then
        FiguresValid = (Trim$(num) = "" And Trim$(den) = "")
    Else
        FiguresValid = (Val(Trim$(den)) <> 0)
    End If
End Function

Private Sub WriteNumber(ByVal target As Range, ByVal s As String)
    If Trim$(s) = "" Then
        target.ClearContents
    Else
        target.Value = Val(Trim$(s))
    End If
End Sub

Private Function FindColumn(header() As String, ByVal names As String) As Long
    Dim i As Long, j As Long, wanted() As String, h As String
    wanted = Split(names, "|")
    FindColumn = -1
    For i = LBound(header) To UBound(header)
        h = LCase$(Trim$(Replace(header(i), ChrW(&HFEFF), "")))
        For j = LBound(wanted) To UBound(wanted)
            If h = wanted(j) Then
                FindColumn = i
                Exit Function
            End If
        Next j
    Next i
End Function

Private Function FindRow(ByVal ws As Worksheet, ByVal contract As String, ByVal kpi As String) As Long
    Dim r As Long, last As Long
    last = ws.Cells(ws.Rows.Count, 1).End(xlUp).Row
    For r = FIRST_ROW To last
        If UCase$(CStr(ws.Cells(r, 1).Value)) = UCase$(contract) And _
           UCase$(CStr(ws.Cells(r, 2).Value)) = UCase$(kpi) Then
            FindRow = r
            Exit Function
        End If
    Next r
End Function

Private Function ReadText(ByVal path As String) As String
    ' Reads the whole file and decodes UTF-8 (ASCII files read the same).
    Dim f As Integer, size As Long, bytes() As Byte, i As Long, b As Long, out As String
    f = FreeFile
    Open path For Binary Access Read As #f
    size = LOF(f)
    If size > 0 Then
        ReDim bytes(0 To size - 1)
        Get #f, , bytes
    End If
    Close #f
    i = 0
    If size >= 3 Then
        If bytes(0) = &HEF And bytes(1) = &HBB And bytes(2) = &HBF Then i = 3
    End If
    Do While i < size
        b = bytes(i)
        If b < &H80 Then
            out = out & Chr$(b)
            i = i + 1
        ElseIf b >= &HC0 And b < &HE0 And i + 1 < size Then
            out = out & ChrW(((b And &H1F) * 64) Or (bytes(i + 1) And &H3F))
            i = i + 2
        ElseIf b >= &HE0 And b < &HF0 And i + 2 < size Then
            out = out & ChrW(((b And &HF) * 4096) Or ((bytes(i + 1) And &H3F) * 64) Or (bytes(i + 2) And &H3F))
            i = i + 3
        Else
            out = out & "?"
            i = i + 1
        End If
    Loop
    ReadText = out
End Function
