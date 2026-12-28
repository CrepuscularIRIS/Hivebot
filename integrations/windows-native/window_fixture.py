"""Local opt-in Windows test target. No desktop enumeration or input generation."""
import ctypes as c
from ctypes import wintypes as w
import os
import sys


def main():
    if sys.platform != 'win32' or os.environ.get('HIVE_TEST_ENVIRONMENT') != 'interactive-fixture':
        raise SystemExit('Only for the Hivebot C test')
    user = c.WinDLL('user32', use_last_error=True)
    kernel = c.WinDLL('kernel32', use_last_error=True)
    ptr = c.c_void_p
    proc = c.WINFUNCTYPE(c.c_ssize_t, w.HWND, w.UINT, w.WPARAM, w.LPARAM)

    class WindowClass(c.Structure):
        _fields_ = [('style', w.UINT), ('procedure', proc), ('classExtra', c.c_int),
                    ('windowExtra', c.c_int), ('instance', ptr), ('icon', ptr),
                    ('cursor', ptr), ('background', ptr), ('menu', w.LPCWSTR), ('name', w.LPCWSTR)]

    def bind(function, result, *args):
        function.argtypes = args
        function.restype = result
        return function

    def checked(value):
        if not value:
            raise c.WinError(c.get_last_error())
        return value

    default = bind(user.DefWindowProcW, c.c_ssize_t, w.HWND, w.UINT, w.WPARAM, w.LPARAM)
    create = bind(user.CreateWindowExW, w.HWND, w.DWORD, w.LPCWSTR, w.LPCWSTR, w.DWORD,
                  c.c_int, c.c_int, c.c_int, c.c_int, w.HWND, ptr, ptr, ptr)
    destroy = bind(user.DestroyWindow, w.BOOL, w.HWND)
    button = None

    @proc
    def receive(hwnd, message, param, source):
        # WM_COMMAND, button ID 1 and BN_CLICKED. Closing never implies success.
        if message == 0x111 and param == 1 and button and source == button:
            print('FIXTURE_CLICKED', flush=True)
            return 0
        if message == 0x113:  # WM_TIMER
            destroy(hwnd)
            return 0
        if message == 2:  # WM_DESTROY
            user.PostQuitMessage(0)
            return 0
        return default(hwnd, message, param, source)

    module = checked(bind(kernel.GetModuleHandleW, ptr, w.LPCWSTR)(None))
    name = 'HivebotFixture'
    cls = WindowClass(procedure=receive, instance=module, name=name)
    checked(bind(user.RegisterClassW, w.WORD, c.POINTER(WindowClass))(c.byref(cls)))
    # Topmost test window with a single large standard Windows button.
    window = checked(create(8, name, 'Hivebot driver fixture', 0x00C80000,
                            8, 8, 380, 255, None, None, module, None))
    button = checked(create(0, 'BUTTON', 'Hivebot test', 0x50000000,
                            0, 0, 380, 255, window, 1, module, None))
    checked(bind(user.SetTimer, c.c_size_t, w.HWND, c.c_size_t, w.UINT, ptr)(window, 1, 45000, None))
    bind(user.ShowWindow, w.BOOL, w.HWND, c.c_int)(window, 4)
    bind(user.UpdateWindow, w.BOOL, w.HWND)(window)
    print('FIXTURE_READY', os.getpid(), window, flush=True)
    msg = w.MSG()
    while user.GetMessageW(c.byref(msg), None, 0, 0) > 0:
        user.TranslateMessage(c.byref(msg))
        user.DispatchMessageW(c.byref(msg))


if __name__ == '__main__':
    main()
