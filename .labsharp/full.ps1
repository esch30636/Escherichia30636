param([string[]]$views)
$env:QT_SCALE_FACTOR='1'
$profileDir=(Resolve-Path '.labsharp/profile').Path
foreach($v in $views){
 $k,$filter,$id=$v.Split(';')
 $src=(Resolve-Path "计算机网络/实验/实验一/抓包记录/$k.pcapng").Path
 $opts='-P "persconf:'+$profileDir+'" -r "'+$src+'" -n -Y "'+$filter+'" -o gui.qt.font_name:Consolas,15,-1,5,50,0,0,0,0,0 -o gui.packet_list_colorize:FALSE -o "gui.column.format:\"No.\",\"%m\",\"Source\",\"%s\",\"Destination\",\"%d\",\"Protocol\",\"%p\",\"Length\",\"%L\",\"Info\",\"%i\""'
 $opts=$opts.Replace('Consolas,15','Consolas,10')
 if($id){$opts+=' -g '+$id}
 Start-Process 'D:/Applications/wireshark/Wireshark.exe' -ArgumentList $opts -WindowStyle Maximized
}
