"""Use existing MSVC only; pure C DLL has no CRT/dependency installation."""
import ctypes
import json
import subprocess
from common import BASE,save
tool=__import__('pathlib').Path('C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/VC/Tools/MSVC/14.44.35207/bin/Hostx64/x64')
commands=[]
for args in ([str(tool/'cl.exe'),'/nologo','/O2','/GS-','/Zl','/c',str(BASE/'native_union.c'),'/Fo'+str(BASE/'native_union.obj')],[str(tool/'link.exe'),'/NOLOGO','/DLL','/NOENTRY','/NODEFAULTLIB','/MACHINE:X64',str(BASE/'native_union.obj'),'/OUT:'+str(BASE/'native_union.dll')]):
    try:r=subprocess.run(args,cwd=BASE,capture_output=True,text=True,encoding='utf-8',errors='replace');row=dict(command=args,returncode=r.returncode,output=r.stdout+r.stderr)
    except Exception as e:row=dict(command=args,returncode=None,error=repr(e))
    commands.append(row)
    if row['returncode']!=0:break
result=dict(commands=commands,built=(BASE/'native_union.dll').exists())
if result['built']:
    try:lib=ctypes.CDLL(str(BASE/'native_union.dll'));result['loaded']=True
    except Exception as e:result.update(loaded=False,load_error=repr(e))
save('native-build.json',result);print(json.dumps(result,indent=2))
