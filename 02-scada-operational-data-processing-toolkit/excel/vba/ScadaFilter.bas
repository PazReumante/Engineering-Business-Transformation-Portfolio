Attribute VB_Name = "ScadaFilter"
Option Explicit
' SCADA-02 - exact-mode filter (docs/temporal-contract.md section 4). Arrays only:
' no Dictionary / Collection lookups, no nearest-row logic. A mark is looked up by
' index arithmetic: k = (rowKey - startKey) / step must be a whole number.

Public Type ScadaTable
    Hdr() As String           ' 1..NCols
    Cells() As String         ' 1..NRows, 1..NCols (blank rows already dropped)
    NRows As Long
    NCols As Long
    Ts1 As Long               ' timestamp column, or date column of a pair
    Ts2 As Long               ' time column of a pair, 0 for a single column
    TsLabel As String
End Type

Public Type ScadaResult
    NMarks As Long
    NVal As Long
    Status() As String        ' 1..NMarks : ok | missing | conflict | invalid_value
    Values() As String        ' 1..NMarks, 1..NVal (as read, trimmed)
    BadCols() As String       ' 1..NMarks : comma-separated invalid columns
    Expected As Long
    Ok As Long
    Missing As Long
    Conflict As Long
    InvalidValue As Long
    DuplicatesCollapsed As Long
    InvalidTimestamp As Long
    OutOfWindow As Long
    RowsRead As Long
End Type

Private Function LowTrim(ByVal s As String) As String
    LowTrim = LCase$(Trim$(s))
End Function

Private Function ColIndex(ByRef lowHdr() As String, ByVal n As Long, ByVal name As String) As Long
    Dim i As Long
    For i = 1 To n
        If lowHdr(i) = name Then ColIndex = i: Exit Function
    Next i
End Function

' Timestamp sources present in a header row: "timestamp", ..., "date+time", "fecha+hora".
Public Function SourcesInRow(ByRef fields() As String, ByVal n As Long, ByRef out() As String) As Long
    Dim low() As String, i As Long, k As Long, singles As Variant
    ReDim low(1 To IIf(n < 1, 1, n))
    For i = 1 To n: low(i) = LowTrim(fields(i)): Next i
    ReDim out(1 To 6)
    singles = Array("timestamp", "datetime", "date_time", "fecha_hora")
    For i = 0 To 3
        If ColIndex(low, n, CStr(singles(i))) > 0 Then k = k + 1: out(k) = CStr(singles(i))
    Next i
    If ColIndex(low, n, "date") > 0 And ColIndex(low, n, "time") > 0 Then k = k + 1: out(k) = "date+time"
    If ColIndex(low, n, "fecha") > 0 And ColIndex(low, n, "hora") > 0 Then k = k + 1: out(k) = "fecha+hora"
    SourcesInRow = k
End Function

' Locates the header (first of the first 50 lines holding a timestamp source).
' raw(1..R, 1..C) holds text. Returns the header line and the sources found there.
Public Function FindHeader(ByRef raw() As String, ByRef srcs() As String, ByRef nSrc As Long) As Long
    Dim r As Long, c As Long, nC As Long, lim As Long, f() As String
    nC = UBound(raw, 2)
    lim = UBound(raw, 1)
    If lim > 50 Then lim = 50
    ReDim f(1 To nC)
    For r = 1 To lim
        For c = 1 To nC: f(c) = raw(r, c): Next c
        nSrc = SourcesInRow(f, nC, srcs)
        If nSrc > 0 Then FindHeader = r: Exit Function
    Next r
    Err.Raise ERR_HEADER, "ScadaFilter", "No header with a timestamp column in the first 50 lines."
End Function

' Builds the table. tsChoice = "" -> error if the header is ambiguous.
Public Sub BuildTable(ByRef raw() As String, ByVal tsChoice As String, ByRef t As ScadaTable)
    Dim srcs() As String, nSrc As Long, hr As Long, i As Long, c As Long, r As Long
    Dim low() As String, chosen As String, nC As Long, rr As Long, blank As Boolean, found As Boolean
    hr = FindHeader(raw, srcs, nSrc)
    If tsChoice = "" Then
        If nSrc > 1 Then Err.Raise ERR_AMBIGUOUS, "ScadaFilter", "Several timestamp sources in the header; choose one."
        chosen = srcs(1)
    Else
        chosen = LowTrim(tsChoice)
        For i = 1 To nSrc
            If srcs(i) = chosen Then found = True
        Next i
        If Not found Then Err.Raise ERR_BAD_REQUEST, "ScadaFilter", "Requested timestamp source '" & tsChoice & "' is not in the header."
    End If
    nC = UBound(raw, 2)
    ' trailing header columns that are empty are not columns
    Do While nC > 1 And Trim$(raw(hr, nC)) = ""
        nC = nC - 1
    Loop
    t.NCols = nC
    ReDim t.Hdr(1 To nC)
    ReDim low(1 To nC)
    For c = 1 To nC
        t.Hdr(c) = Trim$(raw(hr, c))
        low(c) = LCase$(t.Hdr(c))
    Next c
    t.TsLabel = chosen
    t.Ts2 = 0
    If InStr(chosen, "+") > 0 Then
        t.Ts1 = ColIndex(low, nC, Left$(chosen, InStr(chosen, "+") - 1))
        t.Ts2 = ColIndex(low, nC, Mid$(chosen, InStr(chosen, "+") + 1))
    Else
        t.Ts1 = ColIndex(low, nC, chosen)
    End If
    ' body rows after the header, blank rows dropped
    t.NRows = 0
    For r = hr + 1 To UBound(raw, 1)
        blank = True
        For c = 1 To nC
            If Trim$(raw(r, c)) <> "" Then blank = False: Exit For
        Next c
        If Not blank Then t.NRows = t.NRows + 1
    Next r
    ReDim t.Cells(1 To IIf(t.NRows < 1, 1, t.NRows), 1 To nC)
    rr = 0
    For r = hr + 1 To UBound(raw, 1)
        blank = True
        For c = 1 To nC
            If Trim$(raw(r, c)) <> "" Then blank = False: Exit For
        Next c
        If Not blank Then
            rr = rr + 1
            For c = 1 To nC: t.Cells(rr, c) = raw(r, c): Next c
        End If
    Next r
End Sub

Public Function RowKey(ByRef t As ScadaTable, ByVal r As Long, ByRef key As Double) As Boolean
    If t.Ts2 = 0 Then
        RowKey = ParseTimestamp(t.Cells(r, t.Ts1), key)
    Else
        RowKey = ParseDateTimePair(t.Cells(r, t.Ts1), t.Cells(r, t.Ts2), key)
    End If
End Function

Private Function SameValues(ByRef t As ScadaTable, ByVal r1 As Long, ByVal r2 As Long, ByRef vc() As Long, ByVal nv As Long) As Boolean
    Dim j As Long, a As String, b As String, va As Double, vb As Double, na As Boolean, nb As Boolean
    For j = 1 To nv
        a = Trim$(t.Cells(r1, vc(j)))
        b = Trim$(t.Cells(r2, vc(j)))
        na = ParseNum(a, va)
        nb = ParseNum(b, vb)
        If na <> nb Then Exit Function
        If na Then
            If va <> vb Then Exit Function
        ElseIf StrComp(a, b, vbBinaryCompare) <> 0 Then
            Exit Function
        End If
    Next j
    SameValues = True
End Function

' First valid timestamp of the table (default window = that day, 00:00:00 .. +24 h).
Public Function FirstValidKey(ByRef t As ScadaTable, ByRef key As Double) As Boolean
    Dim r As Long
    For r = 1 To t.NRows
        If RowKey(t, r, key) Then FirstValidKey = True: Exit Function
    Next r
End Function

' Exact-mode selection. vc(1..nv) = value columns; hasRng/lo/hi = plausible range per value column.
Public Sub SelectExact(ByRef t As ScadaTable, ByRef vc() As Long, ByVal nv As Long, _
                       ByRef hasRng() As Boolean, ByRef lo() As Double, ByRef hi() As Double, _
                       ByVal startKey As Double, ByVal durS As Long, ByVal stepS As Long, _
                       ByRef res As ScadaResult)
    Dim n As Long, k As Long, r As Long, j As Long, key As Double, off As Double, q As Double
    Dim stepUs As Double, durUs As Double, sod As Double
    Dim cnt() As Long, firstRow() As Long, conf() As Boolean
    Dim v As Double, bad As String, s As String

    If stepS <= 0 Or durS <= 0 Then Err.Raise ERR_BAD_REQUEST, "ScadaFilter", "Step and duration must be positive."
    If durS Mod stepS <> 0 Then Err.Raise ERR_BAD_REQUEST, "ScadaFilter", "The step must divide the window duration exactly."
    stepUs = stepS * US_PER_SEC
    durUs = durS * US_PER_SEC
    sod = startKey - Int(startKey / US_PER_DAY) * US_PER_DAY
    If sod - Int(sod / stepUs) * stepUs <> 0 Then Err.Raise ERR_BAD_REQUEST, "ScadaFilter", "The window start must be aligned to the step."

    n = durS \ stepS
    res.NMarks = n
    res.NVal = nv
    ReDim cnt(1 To n): ReDim firstRow(1 To n): ReDim conf(1 To n)
    ReDim res.Status(1 To n): ReDim res.BadCols(1 To n)
    ReDim res.Values(1 To n, 1 To IIf(nv < 1, 1, nv))
    res.Expected = n
    res.Ok = 0: res.Missing = 0: res.Conflict = 0: res.InvalidValue = 0
    res.DuplicatesCollapsed = 0: res.InvalidTimestamp = 0: res.OutOfWindow = 0
    res.RowsRead = t.NRows

    For r = 1 To t.NRows
        If Not RowKey(t, r, key) Then
            res.InvalidTimestamp = res.InvalidTimestamp + 1
        Else
            off = key - startKey
            If off < 0 Or off >= durUs Then
                res.OutOfWindow = res.OutOfWindow + 1
            Else
                q = off / stepUs
                If q = Int(q) Then
                    k = CLng(q) + 1
                    cnt(k) = cnt(k) + 1
                    If cnt(k) = 1 Then
                        firstRow(k) = r
                    ElseIf Not conf(k) Then
                        If Not SameValues(t, firstRow(k), r, vc, nv) Then conf(k) = True
                    End If
                End If
            End If
        End If
    Next r

    For k = 1 To n
        If cnt(k) = 0 Then
            res.Status(k) = "missing": res.Missing = res.Missing + 1
        ElseIf conf(k) Then
            res.Status(k) = "conflict": res.Conflict = res.Conflict + 1
        Else
            res.DuplicatesCollapsed = res.DuplicatesCollapsed + cnt(k) - 1
            bad = ""
            For j = 1 To nv
                s = Trim$(t.Cells(firstRow(k), vc(j)))
                res.Values(k, j) = s
                If Not ParseNum(s, v) Then
                    bad = bad & IIf(bad = "", "", ",") & t.Hdr(vc(j))
                ElseIf v = SENTINEL_VALUE Then
                    bad = bad & IIf(bad = "", "", ",") & t.Hdr(vc(j))
                ElseIf hasRng(j) Then
                    If v < lo(j) Or v > hi(j) Then bad = bad & IIf(bad = "", "", ",") & t.Hdr(vc(j))
                End If
            Next j
            res.BadCols(k) = bad
            If bad = "" Then
                res.Status(k) = "ok": res.Ok = res.Ok + 1
            Else
                res.Status(k) = "invalid_value": res.InvalidValue = res.InvalidValue + 1
            End If
        End If
    Next k
End Sub
