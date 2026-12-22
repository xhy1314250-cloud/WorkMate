using System;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Windows.Forms;
[assembly: AssemblyTitle("WorkMate Setup")]
[assembly: AssemblyCompany("Haoxiang Yang")]
[assembly: AssemblyVersion("0.5.0.0")]
class Setup {
 static void Extract(string path) {
  if(Directory.Exists(path)||File.Exists(path)) throw new IOException("Destination already exists. Existing files were left in place.");
  Directory.CreateDirectory(path);
  using(var s=Assembly.GetExecutingAssembly().GetManifestResourceStream("package.zip"))
  using(var z=new ZipArchive(s,ZipArchiveMode.Read)){
   foreach(var entry in z.Entries) {
    if(entry.FullName!="WorkMate/"+entry.Name || entry.Name.Contains("\\") || entry.Name.Contains(":") || entry.Name==".." || entry.Name==".") throw new IOException("Unexpected package path.");
    using(var from=entry.Open())
    using(var to=new FileStream(Path.Combine(path,entry.Name),FileMode.CreateNew,FileAccess.Write))from.CopyTo(to);
   }
  }
 }
 [STAThread] static int Main(string[] args){
  try{
   if(args.Length==2 && args[0]=="--extract"){ Extract(Path.GetFullPath(args[1]));return 0; }
   string path=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"Programs","WorkMate-0.5.0-rc");
   if(MessageBox.Show("Install WorkMate 0.5.0 RC for this user?\n"+path+"\n\nRequires Python 3.11+, Pillow and cryptography. Dependencies are installed separately.\nFree for personal, non-commercial use. Business use requires a paid licence.\n\nThis does not migrate records.","WorkMate Setup",MessageBoxButtons.OKCancel)!=DialogResult.OK)return 1;
   Extract(path);
   string start=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs),"WorkMate 0.5.0 RC.lnk");
   if(!File.Exists(start)){
    dynamic shell=Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
    dynamic link=shell.CreateShortcut(start);
    link.TargetPath=Path.Combine(path,"Start-WorkMate.cmd");
    link.WorkingDirectory=path;
    link.Save();
   }
   MessageBox.Show("Installed. See README.md in the installation folder for dependencies. Start WorkMate from the Start menu.\n"+path,"WorkMate Setup");
   return 0;
  }catch(Exception e){if(args.Length==0)MessageBox.Show(e.Message,"WorkMate Setup");return 2;}
 }
}
