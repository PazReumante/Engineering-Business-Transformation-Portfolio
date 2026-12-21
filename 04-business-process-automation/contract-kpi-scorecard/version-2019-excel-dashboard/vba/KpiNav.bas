Attribute VB_Name = "KpiNav"
Option Explicit
' BPA-04 - navigation buttons. Dashboard: "Hoja maestra". Each contract sheet: "Dashboard",
' "Contrato anterior" and "Contrato siguiente". Maestra: "Dashboard".

Private Const LETTERS As String = "ABCDEFG"
Private Const PREFIX As String = "Contrato "

Public Sub IrDashboard()
    GoToSheet "Dashboard"
End Sub

Public Sub IrMaestra()
    GoToSheet "Maestra"
End Sub

Public Sub ContratoSiguiente()
    StepContract 1
End Sub

Public Sub ContratoAnterior()
    StepContract -1
End Sub

Public Function NextContract(ByVal sheetName As String, ByVal delta As Long) As String
    ' Name of the contract sheet delta places after sheetName, wrapping from G to A.
    Dim idx As Long, n As Long
    n = Len(LETTERS)
    If Left$(sheetName, Len(PREFIX)) = PREFIX Then idx = InStr(1, LETTERS, Mid$(sheetName, Len(PREFIX) + 1, 1))
    If idx = 0 Then
        idx = 1
    Else
        idx = ((idx - 1 + delta) Mod n + n) Mod n + 1
    End If
    NextContract = PREFIX & Mid$(LETTERS, idx, 1)
End Function

Private Sub StepContract(ByVal delta As Long)
    GoToSheet NextContract(ActiveSheet.Name, delta)
End Sub

Private Sub GoToSheet(ByVal sheetName As String)
    ThisWorkbook.Worksheets(sheetName).Activate
    ThisWorkbook.Worksheets(sheetName).Range("A1").Select
End Sub
