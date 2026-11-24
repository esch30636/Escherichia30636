using System;
using System.IO;
using System.Text;
using System.Diagnostics;
using System.Threading;
class XingYanBackgroundCompiler {
 static string Q(string value) { return "\"" + value + "\""; }
 [STAThread]
 static int Main(string[] args) {
  string dir=AppDomain.CurrentDomain.BaseDirectory;
  string root=Directory.GetParent(dir.TrimEnd(Path.DirectorySeparatorChar)).FullName;
  string runLog=Path.Combine(dir,"background-launch.log");
  try {
   string batch=Path.Combine(root,"DosBox.bat");
   if(args.Length!=1 || !String.Equals(Path.GetFullPath(args[0]),batch,StringComparison.OrdinalIgnoreCase)) {
    File.WriteAllText(runLog,"This launcher is reserved for the XingYan compiler batch. Original DOSBox: "+Path.Combine(dir,"dosbox-engine.exe"));
    return 64;
   }
   if(!File.Exists(batch)) throw new FileNotFoundException("Compiler batch not found",batch);
   string config=Path.Combine(dir,"xingyan-background.conf");
   string text="[sdl]\r\nfullscreen=false\r\noutput=surface\r\nwaitonerror=false\r\n"+
    "[render]\r\nframeskip=10\r\nscaler=none\r\n[cpu]\r\ncycles=20000\r\n"+
    "[mixer]\r\nnosound=true\r\n[midi]\r\nmpu401=none\r\n[sblaster]\r\nsbtype=none\r\n"+
    "[speaker]\r\npcspeaker=false\r\n[autoexec]\r\nmount c "+Q(root)+"\r\nmount d "+Q(root)+
    "\r\nc:\r\ncall c:\\DosBox.bat\r\nexit\r\n";
   File.WriteAllText(config,text,Encoding.ASCII);
   ProcessStartInfo info=new ProcessStartInfo(Path.Combine(dir,"dosbox-engine.exe"),"-conf "+Q(config));
   info.WorkingDirectory=root;info.UseShellExecute=false;info.CreateNoWindow=true;info.WindowStyle=ProcessWindowStyle.Hidden;
   info.EnvironmentVariables["SDL_VIDEODRIVER"]="dummy";info.EnvironmentVariables["SDL_AUDIODRIVER"]="dummy";
   info.RedirectStandardOutput=true;info.RedirectStandardError=true;
   StringBuilder output=new StringBuilder();
   using(Process p=new Process()) {
    p.StartInfo=info;
    p.OutputDataReceived+=(s,e)=>{if(e.Data!=null)lock(output)output.AppendLine(e.Data);};
    p.ErrorDataReceived+=(s,e)=>{if(e.Data!=null)lock(output)output.AppendLine(e.Data);};
    p.Start();p.BeginOutputReadLine();p.BeginErrorReadLine();
    try {p.PriorityClass=ProcessPriorityClass.BelowNormal;}catch{}
    if(!p.WaitForExit(60000)){try{p.Kill();p.WaitForExit();}catch{}File.WriteAllText(runLog,"Compiler timeout after 60 seconds.");return 124;}
    p.WaitForExit();File.WriteAllText(runLog,output.ToString());return p.ExitCode;
   }
  } catch(Exception error) {try{File.WriteAllText(runLog,error.ToString());}catch{}return 1;}
 }
}
