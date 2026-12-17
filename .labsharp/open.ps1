param([string[]]$names)
foreach($item in $names){
 if($item -match '^0'){
 $env:QT_SCALE_FACTOR=@{'02c'='2';'03b'='2';'04'='2';'05'='1.45'}[$item]
 $pkt=(Get-Item "计算机网络/实验/实验二/模拟工程/$item*.pkt").FullName
 Start-Process 'D:/Applications/Cisco Packet Tracer 8.2.2/bin/PacketTracer.exe' -ArgumentList ('"'+$pkt+'"') -WindowStyle Maximized
 continue
 }
 $env:QT_SCALE_FACTOR='2.5'
 $k,$filter,$cols=$item.Split(';')
 $src=(Resolve-Path "计算机网络/实验/实验一/抓包记录/$k.pcapng").Path
 $fields='"No.","%m",'+(($cols.Split(',') | ForEach-Object {$label,$field=$_.Split('=');'"'+$label+'","%Cus:'+$field+':0:U"'}) -join ',')
 $opts='-r "'+$src+'" -n -Y "'+$filter+'" -o gui.qt.font_name:Consolas,16,-1,5,50,0,0,0,0,0 -o "gui.column.format:'+$fields.Replace('"','\"')+'"'
 $widths='%m,48,'+(($cols.Split(',') | ForEach-Object {$label,$field=$_.Split('='); $w=switch -Regex ($field){'eth.src|eth.dst|hw_mac' {148;break} 'ip.src|ip.dst|proto_ipv4' {120;break} 'seq_raw|agent|http.host' {112;break} 'content_type' {210;break} default {76}}; '%Cus:'+$field+','+$w}) -join ',')
 $opts+=' -o gui.packet_list_colorize:FALSE'
 Start-Process 'D:/Applications/wireshark/Wireshark.exe' -ArgumentList $opts -WindowStyle Maximized
}
