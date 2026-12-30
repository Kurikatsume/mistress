"""Kill-on-close Windows job for the one Ollama server owned by Mistress."""
import ctypes,os
from ctypes import wintypes as w
class Basic(ctypes.Structure):
    _fields_=[("PerProcessUserTimeLimit",ctypes.c_longlong),("PerJobUserTimeLimit",ctypes.c_longlong),("LimitFlags",w.DWORD),("MinimumWorkingSetSize",ctypes.c_size_t),("MaximumWorkingSetSize",ctypes.c_size_t),("ActiveProcessLimit",w.DWORD),("Affinity",ctypes.c_size_t),("PriorityClass",w.DWORD),("SchedulingClass",w.DWORD)]
class IO(ctypes.Structure):
    _fields_=[(x,ctypes.c_ulonglong) for x in ("ReadOperationCount","WriteOperationCount","OtherOperationCount","ReadTransferCount","WriteTransferCount","OtherTransferCount")]
class Extended(ctypes.Structure):
    _fields_=[("BasicLimitInformation",Basic),("IoInfo",IO)]+[(x,ctypes.c_size_t) for x in ("ProcessMemoryLimit","JobMemoryLimit","PeakProcessMemoryUsed","PeakJobMemoryUsed")]
class Job:
    def __init__(self,proc):
        self.handle=None
        if os.name!="nt":return
        k=ctypes.windll.kernel32
        k.CreateJobObjectW.argtypes=[ctypes.c_void_p,w.LPCWSTR];k.CreateJobObjectW.restype=w.HANDLE
        k.SetInformationJobObject.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD];k.SetInformationJobObject.restype=w.BOOL
        k.AssignProcessToJobObject.argtypes=[w.HANDLE,w.HANDLE];k.AssignProcessToJobObject.restype=w.BOOL
        k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
        h=k.CreateJobObjectW(None,None)
        if not h:raise OSError("Ollama-Prozessgruppe konnte nicht angelegt werden.")
        info=Extended();info.BasicLimitInformation.LimitFlags=0x2000
        if not k.SetInformationJobObject(h,9,ctypes.byref(info),ctypes.sizeof(info)) or not k.AssignProcessToJobObject(h,int(proc._handle)):
            k.CloseHandle(h);raise OSError("Ollama-Prozessgruppe konnte nicht abgesichert werden.")
        self.handle=h
    def close(self):
        if self.handle:
            ctypes.windll.kernel32.CloseHandle(self.handle);self.handle=None
