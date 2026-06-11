import os
import json
import time
from unittest import case
import keyboard
import threading
import socket #networking
import pyautogui as pag # GUI automation
import tkinter as tk # canvas rendering (instruments)
import customtkinter as ctk # GUI library
import win32gui
import math
from screeninfo import get_monitors
from PIL import Image, ImageDraw, ImageFont, ImageTk, ImageGrab #instruments images

# settings
debugMode = False
autoStart = False
UDP_IP = "127.0.0.1"
UDP_PORT = 55278

def SetMonitors():
    global SizeInstrument1X, SizeInstrument1Y, Instrument1X, Instrument1Y, SizeInstrument2X, SizeInstrument2Y, Instrument2X, Instrument2Y
    SizeInstrument1X, SizeInstrument1Y, Instrument1X, Instrument1Y = 1920, 1080, 0, 0
    SizeInstrument2X, SizeInstrument2Y, Instrument2X, Instrument2Y = 1920, 1080, 0, 0
    monitorCount = 0
    for m in get_monitors():
        monitorCount += 1
        if monitorCount == 3:
            Instrument1X = m.x
            Instrument1Y = m.y
            SizeInstrument1X = m.width
            SizeInstrument1Y = m.height
            if debugMode:
                print("DEBUG: " + str(Instrument1X) + ", " + str(Instrument1Y) + ", " + str(Instrument2X) + ", " + str(Instrument2Y) + " Display 1")
        elif monitorCount == 2:
            Instrument2X = m.x
            Instrument2Y = m.y
            SizeInstrument2X = m.width
            SizeInstrument2Y = m.height
            if debugMode:
                print("DEBUG: " + str(Instrument1X) + ", " + str(Instrument1Y) + ", " + str(Instrument2X) + ", " + str(Instrument2Y) + " Display 2")
SetMonitors()

# instrument sizes and positions
Positions = {
    "AirspeedX" : -20,
    "AirspeedY" : -5,
    "AirspeedScale" : 0.8,

    "AirspeedX2" : -20,
    "AirspeedY2" : -5,
    "AirspeedScale2" : 0.8,

    "AltitmeterX" : 880,
    "AltitmeterY" : -25,
    "AltitmeterScale" : 0.84,

    "AltitmeterX2" : 880,
    "AltitmeterY2" : -25,
    "AltitmeterScale2" : 0.84,

    "EvarioX" : -20,
    "EvarioY" : 430,
    "EvarioScale" : 0.7,

    "EvarioX2" : -20,
    "EvarioY2" : 430,
    "EvarioScale2" : 0.7,

    "MechanicalVarioX" : 420,
    "MechanicalVarioY" : -20,
    "MechanicalVarioScale" : 0.8,

    "MechanicalVarioX2" : 420,
    "MechanicalVarioY2" : -20,
    "MechanicalVarioScale2" : 0.8,

    # only change post values unless you want to change the capture size (pre values)
    "LXPreX" : 800,
    "LXPreY" : 1200,
    "LXPostX" : 800,
    "LXPostY" : 150,
    "LXPostScale" : 2.0,

    "LXPreX2" : 800,
    "LXPreY2" : 1200,
    "LXPostX2" : 800,
    "LXPostY2" : 150,
    "LXPostScale2" : 0.1,
}

global DataFile, prevTime, page, inGame, VrMode, DefaultMissionCount, AirspeedNeedleValue, AltitudeNeedleValue, EvarioNeedleValue, EvarioIntegrator, MechVarioNeedleValue, MC
DataFile = None
prevTime = 0
DefaultMissionCount = 1
page = 0
VrMode = False
inGame = False
AirspeedNeedleValue = 0
AltitudeNeedleValue = 0
EvarioNeedleValue = -90
EvarioIntegrator = 0
MechVarioNeedleValue = -90
MC = 0
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def gatherSystemImages():
    global FreeFlightIMG, MultiplayerIMG, PilotIMG, HOST_ADDRESS, JoinIMG, LoadIMG, UserfplIMG, FolderIMG, OkIMG, StartIMG, NameIMG, PilotArrowLeftIMG, PilotArrowRightIMG, Arialfont, ArialfontSmall
    FreeFlightIMG = os.path.join(BASE_DIR, "assets", "FREEFLIGHT.png")
    MultiplayerIMG = os.path.join(BASE_DIR, "assets", "MULTIPLAYER.png")
    PilotIMG = os.path.join(BASE_DIR, "assets", "PILOT.png")
    HOST_ADDRESS = os.path.join(BASE_DIR, "assets", "HOST_ADDRESS.png")
    JoinIMG = os.path.join(BASE_DIR, "assets", "JOIN.png")
    LoadIMG = os.path.join(BASE_DIR, "assets", "LOAD.png")
    UserfplIMG = os.path.join(BASE_DIR, "assets", "USERFLIGHTPLANS.png")
    FolderIMG = os.path.join(BASE_DIR, "assets", "FOLDER.png")
    OkIMG = os.path.join(BASE_DIR, "assets", "OK.png")
    StartIMG = os.path.join(BASE_DIR, "assets", "START.png")
    NameIMG = os.path.join(BASE_DIR, "assets", "NAME.png")
    PilotArrowLeftIMG = os.path.join(BASE_DIR, "assets", "PILOTARROWLEFT.png")
    PilotArrowRightIMG = os.path.join(BASE_DIR, "assets", "PILOTARROWRIGHT.png")
    Arialfont = ImageFont.truetype("arial.ttf", 60)
    ArialfontSmall = ImageFont.truetype("arial.ttf", 40)


def gatherInstrumentImages():
    global AirspeedBackground, AirspeedNeedle, AltitudeBackground, AltitudeNeedle, AltitudeNeedle2, MechVarioBackground, MechVarioNeedle, EvarioBackground, EvarioNeedle, MaccreadyNeedle, EvarioIntegratorNeedle
    AirspeedBackground = Image.open(r"C:\Condor3\Planes\ASK21\Gauges\speed-face.bmp").convert("RGBA").resize((int(Positions["AirspeedScale"]*512), int(Positions["AirspeedScale"]*512)))
    AirspeedNeedle = Image.open(os.path.join(BASE_DIR, "assets", "airspeed-needle-1.png")).convert("RGBA").resize((int(Positions["AirspeedScale"]*512), int(Positions["AirspeedScale"]*512)))
    AltitudeBackground = Image.open(r"C:\Condor3\Gauges\height-face.bmp").convert("RGBA").resize((int(Positions["AltitmeterScale"]*512), int(Positions["AltitmeterScale"]*512)))
    AltitudeNeedle = Image.open(os.path.join(BASE_DIR, "assets", "altitude-needle-1.png")).resize((int(Positions["AltitmeterScale"]*512), int(Positions["AltitmeterScale"]*512)))
    AltitudeNeedle2 = Image.open(os.path.join(BASE_DIR, "assets", "altitude-needle-2.png")).resize((int(Positions["AltitmeterScale"]*512), int(Positions["AltitmeterScale"]*512)))
    MechVarioBackground = Image.open(r"C:\Condor3\Gauges\Vario-face.bmp").convert("RGBA").resize((int(Positions["MechanicalVarioScale"]*512), int(Positions["MechanicalVarioScale"]*512)))
    MechVarioNeedle = Image.open(os.path.join(BASE_DIR, "assets", "mechvario-needle-1.png")).resize((int(Positions["MechanicalVarioScale"]*512), int(Positions["MechanicalVarioScale"]*512)))
    EvarioBackground = Image.open(r"C:\Condor3\Gauges\evario-face.bmp").convert("RGBA").resize((int(Positions["EvarioScale"]*512), int(Positions["EvarioScale"]*512)))
    EvarioNeedle = Image.open(os.path.join(BASE_DIR, "assets", "evario-needle-1.png")).resize((int(Positions["EvarioScale"]*512), int(Positions["EvarioScale"]*512)))
    MaccreadyNeedle = Image.open(os.path.join(BASE_DIR, "assets", "maccready-needle-1.png")).resize((int(Positions["EvarioScale"]*512), int(Positions["EvarioScale"]*512)))
    EvarioIntegratorNeedle = Image.open(os.path.join(BASE_DIR, "assets", "integrator-needle-1.png")).resize((int(Positions["EvarioScale"]*512), int(Positions["EvarioScale"]*512)))

def gatherDataFile():
    global DataFile
    with open(os.path.join(BASE_DIR, "data.json"), "r") as f:
        try:
            DataFile = json.load(f)
            print("DEBUG: Data file loaded successfully")
        except json.JSONDecodeError:
            print("DEBUG: Error loading data file")


def gatherFileNameFPLN(type, index, *kwargs):
    if type == "StartTaskDefault" or type == "StartTaskCustom":
        match type:
            case "StartTaskDefault":
                docs_path = os.path.join(os.path.expanduser("~"), "Documents/Condor3/FlightPlans/lessons")
            case "StartTaskCustom":
                docs_path = os.path.join(os.path.expanduser("~"), "Documents/Condor3/FlightPlans/custom")

        files = [ # gather all files in lessons folder
        f for f in os.listdir(docs_path)
        if os.path.isfile(os.path.join(docs_path, f))
        ]
        files.sort()

        try:
            output = files[index]
        except:
            output = "Empty"

        if debugMode:
            print("DEBUG: " + str(index))

        return output

    elif type == "StartTaskMultiplayer":
        return "multiplayer"
    elif type == "startVRMode":
        return "vrmode"
    elif type == "quitGame":
        return "quit"
    elif type == "nextPage":
        return "next page"
    elif type == "customTask":
        return "custom task"
    elif "redirect" in type:
        return type.split("-")[1]
    else:
        return type

global sock
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_IP, UDP_PORT))
sock.settimeout(0.01)

def getUDPData():
    while True:
        global sock
        global AirspeedNeedleValue
        global AltitudeNeedleValue
        global EvarioNeedleValue
        global EvarioIntegrator
        global MechVarioNeedleValue
        global MC
        try:
            data, addr = sock.recvfrom(1024)
            data = data.decode("utf-8")
        except socket.timeout:
            continue
        
        if data != None:
            lines = data.strip().split("\n")
            for line in lines:
                if "=" in line:
                    key, value = line.split("=", 1)
                    key = key.strip()
                    try:
                        if key == "airspeed":
                            AirspeedNeedleValue = float(value) 
                            if AirspeedNeedleValue < -475:
                                AirspeedNeedleValue = -475
                        elif key == "altitude":
                            AltitudeNeedleValue = float(value) 
                        elif key == "evario":
                            EvarioNeedleValue = -90 + float(value) / 5 * -120
                            if EvarioNeedleValue < -90 -120:
                                EvarioNeedleValue = -90 -120
                            if EvarioNeedleValue > -90 + 120:
                                EvarioNeedleValue = -90 + 120
                        elif key == "integrator":
                            EvarioIntegrator = float(value)
                            if -EvarioIntegrator > 5:
                                EvarioIntegrator = 5
                            if -EvarioIntegrator < -5:
                                EvarioIntegrator = -5
                        elif key == "nettovario":
                            MechVarioNeedleValue = -90 + float(value) / 5 * -140
                            if MechVarioNeedleValue < -90 -140: # basic limit (im lazy)
                                MechVarioNeedleValue = -90 -140
                            if MechVarioNeedleValue > -90 + 140:
                                MechVarioNeedleValue = -90 + 140
                        elif key == "MC":
                            MC = float(value)
                    except:
                        continue
        
        elif debugMode:
            AirspeedNeedleValue = math.sin(time.time()) * -360
            AltitudeNeedleValue = math.sin(time.time()) * -360
            EvarioNeedleValue = math.sin(time.time()) * -360
            EvarioIntegrator = math.sin(time.time()) * -360
            MechVarioNeedleValue = math.sin(time.time()) * -360
    time.sleep(1)
        #if debugMode:
            #print("DEBUG: " + str(dataProcessed))

def locateIMG(SearchIMage, conf):
    global inGame
    image = None
    while not image:
        try:
            image = pag.locateOnScreen(SearchIMage, confidence=conf)
            if debugMode:
                print("DEBUG: found")
            return image
        except:
            if debugMode:
                print("DEBUG: not Found")

        time.sleep(0.01)
    
def isRunning(process_name):
    tasks = os.popen('tasklist').read().lower()
    return process_name.lower() in tasks     

def startTask(type, index):
    global inGame
    startCondor()
    if debugMode:
        print(f"DEBUG: Starting task with type {type} and index {index}")
    if inGame == False:
        inGame = True
        
        if type == "default":
            CurrentTask = os.path.join(os.path.expanduser("~"), "Documents/Condor3/FlightPlans/lessons", gatherFileNameFPLN("StartTaskDefault", index)).replace("\\", "/")
        elif type == "custom":
            CurrentTask = os.path.join(os.path.expanduser("~"), "Documents/Condor3/FlightPlans/custom", gatherFileNameFPLN("StartTaskCustom", index)).replace("\\", "/")
        if debugMode:
            print("DEBUG: Current task path: " + CurrentTask)


        with open(CurrentTask, "r") as f:
            data = f.read()
        
        with open(os.path.join(os.path.expanduser("~"), "Documents/Condor3/FlightPlans", "main.fpl"), "w") as f:
            f.write(data)

        FreeFlightLOC = locateIMG(FreeFlightIMG, 0.9)
        pag.click(FreeFlightLOC)

        LoadLOC = locateIMG(LoadIMG, 0.9)
        pag.click(LoadLOC)

        UserfplLOC = locateIMG(UserfplIMG, 0.9)
        pag.click(UserfplLOC)

        OkLOC = locateIMG(OkIMG, 0.9)
        pag.click(OkLOC)

        StartLOC = locateIMG(StartIMG, 0.9)
        pag.click(StartLOC)

        print("Task started successfully.")
    
    elif type == "multiplayer":
        MultiplayerLOC = locateIMG(MultiplayerIMG, 0.8)
        pag.click(MultiplayerLOC)

        time.sleep(0.1)

        HostAddressLOC = locateIMG(HOST_ADDRESS, 0.9)
        center_x, center_y = pag.center(HostAddressLOC)
        pag.click(center_x, center_y + ((index+3) * 20))

        JoinLOC = locateIMG(JoinIMG, 0.9)
        pag.click(JoinLOC)

#TODO finish vrMode start
def startVRMode():
    global inGame, VrMode
    VrMode != VrMode
    print(f"DEBUG: VR Mode set to {VrMode}")
    startCondor()

    PilotLOC = locateIMG(PilotIMG, 0.8)
    pag.click(PilotLOC)

    PilotArrowLeftLOC = locateIMG(PilotArrowLeftIMG, 0.8)
    for i in range(10):
        pag.click(PilotArrowLeftLOC)

    if VrMode == True:
        PilotArrowRightLOC = locateIMG(PilotArrowRightIMG, 0.8)
        pag.click(PilotArrowRightLOC)
    else:
        pass
    
    OkIMGLOC = locateIMG(OkIMG, 0.8)
    pag.click(OkIMGLOC)

    time.sleep(1)

    quitGame()
    # open the right preset profile

def startCondor():
    global inGame
    if not isRunning("Condor.exe"):
        os.startfile("C:/Condor3/Condor.exe")
        inGame = False
    elif isRunning("Condor.exe") and inGame == False:
        print("Condor is already running. Attempting to restart...")
        quitGame()
        os.startfile("C:/Condor3/Condor.exe")

# GUI for shortcuts
class ShortcutGUI(ctk.CTkToplevel):
    def __init__(self):
        super().__init__()
        pageLength = 1
        self.buttons = []
        for i in DataFile["ChildrenShortcutGui"]:
            if i["page"] == 1:
                pageLength += 1

        self.geometry(f"600x{pageLength*60+30}+100+25")
        self.title("VEZC Condor Simulator")
        self.resizable(True, True)
        self.gatherButtons()

    def quitGame(self):
        os.system("taskkill /im Condor.exe /f")
        os.system("taskkill /im LXsim.exe /f")
        print("Task quit successfully.")
        self.focus_force()
        
        
    def InputHandler(self, type, *kwargs):
        try:
            if type.name != None:
                if debugMode:
                    print("DEBUG: Key pressed: " + type.name)
                for i in DataFile["ChildrenShortcutGui"]:
                    if type.name == i["key"]:
                        match i["type"]:
                            case "StartTaskDefault":
                                startTask("default", i["index"])
                            case "StartTaskCustom":
                                startTask("custom", i["index"])
                            case "quitGame":
                                self.quitGame()
                            case "customTask":
                                self.gatherButtons(5)
                            case "nextPage":
                                self.gatherButtons(i["index"])
                            case "redirect":
                                self.gatherButtons(i["index"])
        except:
            match type:
                case "StartTaskDefault":
                    startTask("default", kwargs[0])
                case "StartTaskCustom":
                    startTask("custom", kwargs[0])
                case "quitGame":
                    self.quitGame()
                case "customTask":
                    self.gatherButtons(5)
                case "nextPage":
                    self.gatherButtons(kwargs[0])
                case _:
                    if "redirect" in type:
                        self.gatherButtons(kwargs[0])

    def gatherButtons(self, *kwargs):
        pagelength = 1
        if kwargs:
            page = kwargs[0]
        else:
            page = 1
        
        if hasattr(self, "buttons"):
            for button, description, index in self.buttons:
                button.destroy()
                description.destroy()
                index.destroy()
                print("DEBUG: Button destroyed")

        self.buttons = []

        for i in DataFile["ChildrenShortcutGui"]:
            if i["page"] == page:
                pagelength += 1
                textcolor = (50,50,50)
                image = Image.open(os.path.join(BASE_DIR, "assets", i["image"]))
                imageCtk = ctk.CTkImage(light_image=image, dark_image=image, size=(200, 50))
                index = ctk.CTkButton(self, text=i["key"], command=lambda i=i: self.InputHandler(i["type"], i["index"]), width=50, height=50)
                try:
                    ImageDraw.Draw(image).text((10, 10), gatherFileNameFPLN(i["type"], i["index"]).replace(".fpl", "").split("-")[0], font=Arialfont, fill=textcolor)
                    button = ctk.CTkButton(self, text="", command=lambda i=i: self.InputHandler(i["type"], i["index"]), image=imageCtk, width=200, height=50, fg_color="transparent")
                    description = ctk.CTkLabel(self, text=i["description"], width=300, height=50)
                except:
                    ImageDraw.Draw(image).text((10, 10), gatherFileNameFPLN(i["type"], i["index"]).replace(".fpl", ""), font=Arialfont, fill=textcolor)
                    button = ctk.CTkButton(self, text="", command=lambda i=i: self.InputHandler(i["type"], i["index"]), image=imageCtk, width=200, height=50, fg_color="transparent")
                    description = ctk.CTkLabel(self, text=i["description"], width=300, height=50)

                button.grid(row=DataFile["ChildrenShortcutGui"].index(i), column=1, padx=10, pady=5)
                index.grid(row=DataFile["ChildrenShortcutGui"].index(i), column=0, padx=10, pady=5)
                description.grid(row=DataFile["ChildrenShortcutGui"].index(i), column=2, padx=10, pady=5)
                self.buttons.append((button, description, index))
        self.geometry(f"600x{pagelength*60+30}+100+25")


# TODO customm instruments for each aircraft 
class InstrumentsGUI(ctk.CTkToplevel):
    def __init__(self):
        super().__init__()
        self.geometry(f"{SizeInstrument1X}x{SizeInstrument1Y}+{Instrument1X}+{Instrument1Y}")
        self.title("VEZC Instrument Panel")
        self.resizable(False, False)

        self.canvas = tk.Canvas(self, width=SizeInstrument1X, height=SizeInstrument1Y, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        
        self.EvarioTextLayer = Image.new("RGBA", (512,512), (0,0,0,0))

        self.LXCapture = Image.new("RGB", (Positions["LXPreX"], Positions["LXPreY"]), (0,0,0))
        self.LXPhoto = ImageTk.PhotoImage(self.LXCapture)
        self.LXImage = self.canvas.create_image(Positions["LXPostX"], Positions["LXPostY"], anchor="nw", image=self.LXPhoto)
        self.LXImg = None
        self.lastLXCapture = time.time()

        self.Airspeed = Image.new("RGBA", (int(Positions["AirspeedScale"]*512), int(Positions["AirspeedScale"]*512)), (0,0,0,0))
        self.AirspeedPhoto = ImageTk.PhotoImage(self.Airspeed)
        self.AirspeedImage = self.canvas.create_image(Positions["AirspeedX"], Positions["AirspeedY"], anchor="nw", image=self.AirspeedPhoto)

        self.Altitude = Image.new("RGBA", (int(Positions["AltitmeterScale"]*512), int(Positions["AltitmeterScale"]*512)), (0,0,0,0))
        self.AltitudePhoto = ImageTk.PhotoImage(self.Altitude)
        self.AltitudeImage = self.canvas.create_image(Positions["AltitmeterX"], Positions["AltitmeterY"], anchor="nw", image=self.AltitudePhoto)

        self.MechVario = Image.new("RGBA", (int(Positions["MechanicalVarioScale"]*512), int(Positions["MechanicalVarioScale"]*512)), (0,0,0,0))
        self.MechVarioPhoto = ImageTk.PhotoImage(self.MechVario)
        self.MechVarioImage = self.canvas.create_image(Positions["MechanicalVarioX"], Positions["MechanicalVarioY"], anchor="nw", image=self.MechVarioPhoto)

        self.Evario = Image.new("RGBA", (int(Positions["EvarioScale"]*512), int(Positions["EvarioScale"]*512)), (0,0,0,0))
        self.EvarioPhoto = ImageTk.PhotoImage(self.Evario)
        self.EvarioImage = self.canvas.create_image(Positions["EvarioX"], Positions["EvarioY"], anchor="nw", image=self.EvarioPhoto)

    def UpdateInstruments(self):
        global AirspeedNeedleValue, AltitudeNeedleValue, EvarioNeedleValue, EvarioIntegrator, MechVarioNeedleValue, prevTime, MC

        delta = time.time() - prevTime
        prevTime = time.time()
        # LX CAPTURE
        hwndString = win32gui.FindWindow(None, "LXSim v9.0.24")
        if hwndString and time.time() - self.lastLXCapture > 0.2:
            left = int(Positions["LXPreX"]/15+5)
            upper = int(Positions["LXPreY"]/8)
            width = int(left + 480)
            height = int(upper + 640)
            self.LXImg = ImageGrab.grab(window=hwndString) #capture window
            self.LXPhoto.paste(self.LXImg)
            self.lastLXCapture = time.time()

        # AIRSPEED
        AirspeedImg = AirspeedNeedle.rotate(AirspeedNeedleValue / (195/3.6) * -360, resample=Image.NEAREST, center=(int(Positions["AirspeedScale"]*256), int(Positions["AirspeedScale"]*256)))
        self.Airspeed.paste(AirspeedBackground)
        self.Airspeed.paste(AirspeedImg, (0,0), AirspeedImg)
        self.AirspeedPhoto.paste(self.Airspeed)

        # ALTITUDE
        AltitudeImg1 = AltitudeNeedle.rotate(AltitudeNeedleValue / 1000 * -360, resample=Image.NEAREST, center=(int(Positions["AltitmeterScale"]*256), int(Positions["AltitmeterScale"]*256)))
        AltitudeImg2 = AltitudeNeedle2.rotate(AltitudeNeedleValue/10 / 1000 * -360, resample=Image.NEAREST, center=(int(Positions["AltitmeterScale2"]*256), int(Positions["AltitmeterScale2"]*256)))
        self.Altitude.paste(AltitudeBackground)
        self.Altitude.paste(AltitudeImg1, (0,0), AltitudeImg1)
        self.Altitude.paste(AltitudeImg2, (0,0), AltitudeImg2)
        self.AltitudePhoto.paste(self.Altitude)

        # MECHANICAL VARIO
        MechVarioImg = MechVarioNeedle.rotate(MechVarioNeedleValue/5 * -140 - 90, resample=Image.NEAREST, center=(int(Positions["MechanicalVarioScale"]*256), int(Positions["MechanicalVarioScale"]*256)))
        self.MechVario.paste(MechVarioBackground)
        self.MechVario.paste(MechVarioImg, (0,0), MechVarioImg)
        self.MechVarioPhoto.paste(self.MechVario)

        # EVARIO
        EvarioImg = EvarioNeedle.rotate(EvarioNeedleValue, resample=Image.NEAREST, center=(int(Positions["EvarioScale"]*256), int(Positions["EvarioScale"]*256)))

        #Maccready calcultations
        INPUT = EvarioIntegrator + MC
        if INPUT > 0.8:
            STF = (0.0355714 - math.sqrt((0.0355714**2)-4*(0.00022381)*(2.19333-INPUT))) / 0.00044762
        elif INPUT < -0.8:
            STF = (0.0355714 + math.sqrt((0.0355714**2)-4*(0.00022381)*(2.19333+INPUT))) / 0.00044762 
        else:
            STF = 90
        MaccreadyDelta = STF - AirspeedNeedleValue * 3.6
        EvarioMaccreadyImg = MaccreadyNeedle.rotate(MaccreadyDelta / 50 *120-90, resample=Image.NEAREST, center=(int(Positions["EvarioScale"]*256), int(Positions["EvarioScale"]*256)))
        EvarIoIntgratorImg = EvarioIntegratorNeedle.rotate(-EvarioIntegrator/5*120-90, resample=Image.NEAREST, center=(int(Positions["EvarioScale"]*256), int(Positions["EvarioScale"]*256)))
        draw = ImageDraw.Draw(self.EvarioTextLayer)
        draw.rectangle((0, 0, 512, 512), fill=(0, 0, 0, 0))
        draw.text((256-150,256-160), f"{round((MechVarioNeedleValue/ 100 / 5 * -140 -90) * 5/140, 1)} m/s", font=ArialfontSmall, fill=(255,255,255))
        draw.text((256-150,256-105), f"{round(EvarioIntegrator, 1)} m/s", font=ArialfontSmall, fill=(255,255,255))
        draw.text((256-150,256-70), f"{MC} Mc setting", font=ArialfontSmall, fill=(255,255,255))
        self.Evario.paste(EvarioBackground)
        self.Evario.paste(EvarioImg, (0,0), EvarioImg)
        self.Evario.paste(EvarioMaccreadyImg, (0,0), EvarioMaccreadyImg)
        self.Evario.paste(EvarIoIntgratorImg, (0,0), EvarIoIntgratorImg)
        self.Evario.paste(self.EvarioTextLayer, (0,0), self.EvarioTextLayer)
        self.EvarioPhoto.paste(self.Evario)

class InstrumentMirrorGUI(ctk.CTkToplevel):
    def __init__(self):
        super().__init__()

        self.geometry(f"{SizeInstrument2X}x{SizeInstrument2Y}+{Instrument2X}+{Instrument2Y}")

        self.title("VEZC Instrument Panel Mirror")
        self.resizable(False, False)

        self.canvas = tk.Canvas(self, width=SizeInstrument2X, height=SizeInstrument2Y, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.EvarioTextLayer = Image.new("RGBA", (512,512), (0,0,0,0))

        self.LXCapture = Image.new("RGB", (Positions["LXPreX2"], Positions["LXPreY2"]), (0,0,0))
        self.LXPhoto = ImageTk.PhotoImage(self.LXCapture)
        self.LXImage = self.canvas.create_image(Positions["LXPostX2"], Positions["LXPostY2"], anchor="nw", image=self.LXPhoto)
        self.lastLXCapture = time.time()

        self.Airspeed = Image.new("RGBA", (int(Positions["AirspeedScale2"]*512), int(Positions["AirspeedScale2"]*512)), (0,0,0,0))
        self.AirspeedPhoto = ImageTk.PhotoImage(self.Airspeed)
        self.AirspeedImage = self.canvas.create_image(Positions["AirspeedX2"], Positions["AirspeedY2"], anchor="nw", image=self.AirspeedPhoto)

        self.Altitude = Image.new("RGBA", (int(Positions["AltitmeterScale2"]*512), int(Positions["AltitmeterScale2"]*512)), (0,0,0,0))
        self.AltitudePhoto = ImageTk.PhotoImage(self.Altitude)
        self.AltitudeImage = self.canvas.create_image(Positions["AltitmeterX2"], Positions["AltitmeterY2"], anchor="nw", image=self.AltitudePhoto)

        self.MechVario = Image.new("RGBA", (int(Positions["MechanicalVarioScale2"]*512), int(Positions["MechanicalVarioScale2"]*512)), (0,0,0,0))
        self.MechVarioPhoto = ImageTk.PhotoImage(self.MechVario)
        self.MechVarioImage = self.canvas.create_image(Positions["MechanicalVarioX2"], Positions["MechanicalVarioY2"], anchor="nw", image=self.MechVarioPhoto)

        self.Evario = Image.new("RGBA", (int(Positions["EvarioScale2"]*512), int(Positions["EvarioScale2"]*512)), (0,0,0,0))
        self.EvarioPhoto = ImageTk.PhotoImage(self.Evario)
        self.EvarioImage = self.canvas.create_image(Positions["EvarioX2"], Positions["EvarioY2"], anchor="nw", image=self.EvarioPhoto)

UDPThread = threading.Thread(target=getUDPData)
UDPThread.start()
print("UDP Thread started")
# start the GUI and main logic loop
# logic first to not get stuck in gui loop
class initwindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("1x1")
        self.title("VEZC Condor Simulator")
        self.resizable(False, False)

        gatherSystemImages()
        gatherInstrumentImages()
        gatherDataFile()

        self.shortcutgui = ShortcutGUI()
        self.instrumentgui = InstrumentsGUI()
        self.instrumentMirror = InstrumentMirrorGUI()

        if autoStart:
            startTask("default", 0)

        keyboard.on_press(self.shortcutgui.InputHandler)

        self.logicLoop()

    def logicLoop(self):
        self.UpdateInstruments()
        self.after(25, self.logicLoop)

    def UpdateInstruments(self):
        self.instrumentgui.UpdateInstruments()
        self.instrumentMirror.AirspeedPhoto.paste(self.instrumentgui.Airspeed.resize((int(Positions["AirspeedScale2"]*512), int(Positions["AirspeedScale2"]*512))))
        self.instrumentMirror.AltitudePhoto.paste(self.instrumentgui.Altitude.resize((int(Positions["AltitmeterScale2"]*512), int(Positions["AltitmeterScale2"]*512))))
        self.instrumentMirror.MechVarioPhoto.paste(self.instrumentgui.MechVario.resize((int(Positions["MechanicalVarioScale2"]*512), int(Positions["MechanicalVarioScale2"]*512))))
        self.instrumentMirror.EvarioPhoto.paste(self.instrumentgui.Evario.resize((int(Positions["EvarioScale2"]*512), int(Positions["EvarioScale2"]*512))))
        if self.instrumentgui.LXImg:
            self.instrumentMirror.LXPhoto.paste(self.instrumentgui.LXImg)



initwindow().mainloop()