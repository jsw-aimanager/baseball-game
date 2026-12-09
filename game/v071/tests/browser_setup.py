import os, shutil
def browser_launch():
    path=os.environ.get("CATCHBALL_BROWSER") or shutil.which("chromium") or shutil.which("google-chrome")
    options={"args":["--enable-unsafe-swiftshader","--use-angle=swiftshader"]}
    if path: options["executable_path"]=path
    if hasattr(os,"geteuid") and os.geteuid()==0: options["args"].append("--no-sandbox")
    return options
