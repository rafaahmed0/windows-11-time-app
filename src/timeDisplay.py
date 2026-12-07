# Functions to create the time display window

# Imports
# Windows API access for Win11 DPI scaling detection
import ctypes
# Enable per-monitor DPI awareness on Windows
try:
    ctypes.windll.user32.SetProcessDpiAwarenessContext(
        ctypes.c_void_p(-4)
    )
except (AttributeError, OSError):
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except (AttributeError, OSError):
        pass

# Main tkinter module for GUI creation
import tkinter as tk
from tkinter import *
# Allows for retrieval and formatting of current time
from time import strftime


# Time application class
class TimeApp:

    # Initilalize the time application window and configurations
    def __init__(self):
        # Create a instance of the Tk class to create main window of the app
        self.root = tk.Tk() 

        # Create the label used to display current time
        self.clockLabel = tk.Label(self.root)
        self.clockLabel.pack(anchor='center')

        # Initialize the clock to 12-hr format on start-up
        self.use24h = False

        # Get screen resolution in px
        screenWidth = self.root.winfo_screenwidth()
        screenHeight = self.root.winfo_screenheight()

        # Get Windows usable screen area (excludes taskbar)
        class RECT(ctypes.Structure):
            _fields_ = [
                ("left", ctypes.c_long),
                ("top", ctypes.c_long),
                ("right", ctypes.c_long),
                ("bottom", ctypes.c_long)
            ]

        workArea = RECT()

        ctypes.windll.user32.SystemParametersInfoW(
            0x0030, 0, ctypes.byref(workArea), 0
        )

        workWidth = workArea.right - workArea.left
        workHeight = workArea.bottom - workArea.top

        # Proportional popup dimensions
        rootWidth = max(200, min(int(workWidth * 0.12), 450))
        rootHeight = max(35, min(int(workHeight * 0.045), 80))

        # Position at bottom-right of usable screen
        margin = 10

        xOffset = workArea.right - rootWidth - margin
        yOffset = workArea.bottom - rootHeight - margin

        self.root.geometry(
            f'{rootWidth}x{rootHeight}+{xOffset}+{yOffset}'
        )
        
        # Match background of root to Windows theme
        self.root.configure(bg='SystemMenu')

        # Mimic transparancy of Windows taskbar menus
        self.root.attributes("-alpha", 0.985)
        
        # Remove app title bar
        self.root.overrideredirect(True) 

        # Allow main window to be displayed on top of other windows
        self.root.attributes('-topmost', True)

        # Immediately hide after creation, should only be shown on icon click event
        self.root.withdraw()

        # Indicate the window is not being displayed
        self.displayed = False

        # Prevent multiple loops
        self.clockRunning = False

    # Function to continuously update the displayed time
    def updateClock(self):
        # H for 24-hr format, %I for 12-hr format
        if self.use24h:
            timeString = strftime('%H:%M:%S')
        else:
            timeString = strftime('%I:%M:%S %p')
        
        # Match Windows default fonts and themes
        CONST_CLOCK_FONT_SIZE = 21
        self.clockLabel.config(text=timeString, font=('Segoe UI Variable Small', CONST_CLOCK_FONT_SIZE), bg='SystemMenu')

        # Update the clock every 1000 ms
        self.clockLabel.after(1000, self.updateClock)
    
    # Function to toggle between 12-hr and 24-hr display formats
    def toggleFormat(self):
        self.use24h = not self.use24h

    def keepOnTop(self):
        HWND_TOPMOST = -1

        SWP_NOMOVE = 0x0002
        SWP_NOSIZE = 0x0001
        SWP_NOACTIVATE = 0x0010

        hwnd = self.root.winfo_id()

        ctypes.windll.user32.SetWindowPos(
            hwnd,
            HWND_TOPMOST,
            0, 0, 0, 0,
            SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE
        )
    
    # Function to show the clock window
    def showWindow(self):
        self.root.deiconify()
        self.root.update_idletasks()

        # Ensure the popup stays above other windows
        self.root.attributes('-topmost', True)
        self.root.lift()
        self.keepOnTop()

        self.displayed = True

        if not self.clockRunning:
            self.clockRunning = True
            self.updateClock()

        return self.displayed
    
    # Function to hide the clock window
    def hideWindow(self):
        self.root.withdraw()
        self.displayed = False

    # Function to toggle window visibility based on the displayed state of the app object
    def toggleWindow(self):
        if(self.displayed):
            self.hideWindow()
        else:
            self.showWindow()
    
    # Function to run the tkinter event loop
    def run(self):
        self.root.mainloop()

    # Function to shut down the app
    def shutdown(self):
        self.root.after(0, self.root.destroy)

# global TimeApp instance
app = TimeApp()
