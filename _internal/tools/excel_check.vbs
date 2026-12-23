Option Explicit
Dim app, book, dash, sheet, pt, cache, k, expected, msg, root, fso, target
Set fso=CreateObject("Scripting.FileSystemObject")
root=fso.GetAbsolutePathName(".")
target=root & "\_internal\evidence\review.xlsx"
Set app=CreateObject("Excel.Application")
On Error Resume Next
Call Verify()
msg=Err.Description
Err.Clear
book.Close False
app.Quit
If msg<>"" Then
 WScript.Echo msg
 WScript.Quit 1
End If
Sub Verify()
 app.Visible=False
 app.DisplayAlerts=False
 app.AutomationSecurity=3
 Set book=app.Workbooks.Open(root & "\excel\Bank_Marketing_Analysis.xlsx",0,True)
 For Each sheet In book.Worksheets
  WScript.Echo sheet.Name & " charts " & sheet.ChartObjects.Count & " tables " & sheet.ListObjects.Count & " pivots " & sheet.PivotTables.Count
 Next
 Set dash=book.Sheets("Dashboard")
 dash.Range("B4").Interior.Color=RGB(200,244,230)
 dash.Range("B4").Font.Bold=True
 dash.Range("B4").Font.Color=RGB(0,70,60)
 dash.Tab.Color=RGB(0,125,105)
 book.Sheets("Pivot Review").Range("A1").Font.Bold=True
 book.Sheets("Pivot Review").Range("A1").Font.Size=14
 expected=Array(36916,27275,21156,16801,13737)
 For k=3 To 7
  dash.Range("B4").Value=k
  app.Calculate
  If Not dash.Range("D7").HasFormula Then Err.Raise 510,,"Missing KPI formula"
  WScript.Echo k & " => " & dash.Range("D7").Value
  If dash.Range("D7").Value<>expected(k-3) Then Err.Raise 511,,"Mismatch"
 Next
 dash.Range("B4").Value=5
 Set pt=book.Sheets("Pivot Review").PivotTables(1)
 pt.RefreshTable
 Set cache=book.SlicerCaches(1)
 cache.ClearManualFilter
 cache.SlicerItems("telephone").Selected=False
 cache.SlicerItems("unknown").Selected=False
 If pt.GetPivotData("Subscriptions","frequency","6+").Value<>180 Then Err.Raise 512,,"Cellular failed"
 cache.ClearManualFilter
 If pt.GetPivotData("Subscriptions","frequency","6+").Value<>253 Then Err.Raise 513,,"Reset failed"
 app.Calculate
 WScript.Echo "Cellular 180 reset 253"
 dash.Activate
 book.SaveCopyAs target
End Sub
