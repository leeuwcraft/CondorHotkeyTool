import os
import time
import keyboard
import socket #networking
import pyautogui as pag # GUI automation
import tkinter as tk # canvas rendering (instruments)
import customtkinter as ctk # GUI library
import win32gui
import math
from PIL import Image, ImageDraw, ImageFont, ImageTk, ImageGrab #instruments images

# settings
debugMode = True
autoStart = False
UDP_IP = "127.0.0.1"
UDP_PORT = 55278

#window sizes and positions
SizeInstrument1X, SizeInstrument1Y, Instrument1X, Instrument1Y = 1920, 1080, -1920, 0
SizeInstrument2X, SizeInstrument2Y, Instrument2X, Instrument2Y = 1920, 1080, 1920, 0
# instrument sizes and positions
Positions = {
    "AirspeedX" : 50,
    "AirspeedY" : 50,
    "AirspeedScale" : 1.0,

    "AirspeedX2" : 50,
    "AirspeedY2" : 50,
    "AirspeedScale2" : 1.0,

    "AltitmeterX" : 600,
    "AltitmeterY" : 50,
    "AltitmeterScale" : 1.0,

    "AltitmeterX2" : 600,
    "AltitmeterY2" : 50,
    "AltitmeterScale2" : 1.0,

    "EvarioX" : 50,
    "EvarioY" : 600,
    "EvarioScale" : 1.0,

    "EvarioX2" : 50,
    "EvarioY2" : 600,
    "EvarioScale2" : 1.0,

    "MechanicalVarioX" : 600,
    "MechanicalVarioY" : 600,
    "MechanicalVarioScale" : 1.0,

    "MechanicalVarioX2" : 600,
    "MechanicalVarioY2" : 600,
    "MechanicalVarioScale2" : 1.0,

    "LXPreSizeX" : 800,
    "LXPreSizeY" : 1200,
    "LXPreX" : 1200,
    "LXPreY" : 50,
    "LXPostScale" : 2.0,

    "LXPreSizeX2" : 800,
    "LXPreSizeY2" : 1200,
    "LXPreX2" : 1200,
    "LXPreY2" : 50,
    "LXPostScale2" : 2.0,
}

keymap = {
    # format is "Key to press": "Index of mission in folder.missiontype(default custom multiplayer nextpage quit or vr).self.description of the button"
    "1": "0.default.Omschrijvingstekst",
    "2": "1.default.Omschrijvingstekst",
    "3": "2.default.Omschrijvingstekst",
    "4": "3.default.Omschrijvingstekst",
    "5": "4.default.Omschrijvingstekst",
    "6": "5.default.Omschrijvingstekst",
    "7": "6.default.Omschrijvingstekst",
    "8": "7.default.Omschrijvingstekst",
    "9": "8.default.Omschrijvingstekst",
    "c": "0.custom. ",
    "v": "0.VR.",
    "n": "0.nextpage.",
    "`": "0.quit.",
}

keymapCustom = {
    "1": "0.Scenery",
    "2": "0.Weather",
    "3": "0.Aircraft",
    "4": "0.Extra",
    "`": "0.Exit",
}

buttonCount = keymap.__len__()
global page
global inGame
global InitValues
global DefaultMissionCount
DefaultMissionCount = 1
page = 0
inGame = False
InitValues = True #allow instruments to be set to 0

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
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
Arialfont = ImageFont.truetype("arial.ttf", 60)
ArialfontSmall = ImageFont.truetype("arial.ttf", 40)

def gatherFileNameFPLN(index):
    docs_path = os.path.join(os.path.expanduser("~"), "Documents/Condor3/FlightPlans/lessons")

    files = [ # gather all files in lessons folder
    f for f in os.listdir(docs_path)
    if os.path.isfile(os.path.join(docs_path, f))
    ]

    if len(files) < buttonCount:
        raise Exception("Not enough flightplans in lessons folder!")

    files.sort()

    try:
        output = files[index]
    except:
        output = "Empty"

    if debugMode:
        print(index)

    return output

def getUDPData():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((UDP_IP, UDP_PORT))
    sock.settimeout(0.01)  # avoid blocking

    try:
        data, addr = sock.recvfrom(1024)
        data = data.decode("utf-8")
    except socket.timeout:
        return
    
    dataProcessed = {}
    if data != None:
        lines = data.strip().split("\n")
        for line in lines:
            if "=" in line:
                key, value = line.split("=", 1)
                key = key.strip()
                try:
                    value = float(value)
                except:
                    pass
                if value != 0:
                    dataProcessed[key] = value
    
    #if debugMode:
        #print("DEBUG: " + str(dataProcessed))
    return dataProcessed

def locateIMG(SearchIMage, conf):
    global inGame
    image = None
    while not image:
        try:
            image = pag.locateOnScreen(SearchIMage, confidence=conf)
            return image
            if debugMode:
                print("found")
        except:
            if debugMode:
                print("not Found")

        time.sleep(0.01)
    
def isRunning(process_name):
    tasks = os.popen('tasklist').read().lower()
    return process_name.lower() in tasks 
 
def startTask(type, index):
    global inGame
    if not isRunning("Condor.exe"):
        os.startfile("C:/Condor3/Condor.exe")
    elif isRunning("Condor.exe") and inGame == False:
        print("Condor is already running. Attempting to restart...")
        quitGame()
        os.startfile("C:/Condor3/Condor.exe")
        

    if type == "custom" or type == "default" and inGame == False:
        inGame = True
        FreeFlightLOC = locateIMG(FreeFlightIMG, 0.8)
        pag.click(FreeFlightLOC)

        time.sleep(0.1)

        LoadLOC = locateIMG(LoadIMG, 0.9)
        pag.click(LoadLOC)

        time.sleep(0.1)

        UserfplLOC = locateIMG(UserfplIMG, 0.9)
        pag.click(UserfplLOC)

        time.sleep(0.1)

        FolderLOC = locateIMG(FolderIMG, 0.9) # get folder location
        NameLOC = locateIMG(NameIMG, 0.9) # get tasks file list

        pag.click(FolderLOC) # open dropdown
        center_x, center_y = pag.center(FolderLOC)
        if type == "default":
            pag.click(center_x, center_y + 60) #click lessons
        elif type == "custom":
            pag.click(center_x, center_y + 40) #click custom
        center_x, center_y = pag.center(NameLOC)
        pag.click(center_x, center_y + (index * 20 + 15)) # select task
        if debugMode:
            time.sleep(2)
        OkPOS = locateIMG(OkIMG, 0.9)
        pag.click(OkPOS) # confirm
        time.sleep(0.5) # TODO t(O) fix
        StartPOS = locateIMG(StartIMG, 0.99)
        pag.click(StartPOS) # start task
        print("Task started successfully.")
    elif type == "multiplayer":
        MultiplayerLOC = locateIMG(MultiplayerIMG, 0.8)
        pag.click(MultiplayerLOC)

        time.sleep(0.1)

        HostAddressLOC = locateIMG(HOST_ADDRESS, 0.9)
        center_x, center_y = pag.center(HostAddressLOC)
        pag.click(center_x, center_y + ((index+3) * 20))  # click input box

        JoinLOC = locateIMG(JoinIMG, 0.9)
        pag.click(JoinLOC)  # click join button

#TODO finish vrMode start
def startVRMode():
    #start condor in the right mode
    global inGame
    if not isRunning("Condor.exe"):
        os.startfile("C:/Condor3/Condor.exe")
        inGame = False
    elif isRunning("Condor.exe") and inGame == False:
        print("Condor is already running. Attempting to restart...")
        os.system("taskkill /im Condor.exe /f")
        inGame = False
        os.startfile("C:/Condor3/Condor.exe")

    PilotLOC = locateIMG(PilotIMG, 0.8)
    pag.click(PilotLOC)

    # open the right preset profile

def quitGame():
    os.system("taskkill /im Condor.exe /f")
    os.system("taskkill /im LXsim.exe /f")
    print("Task quit successfully.")

#TODO page system
#TODO REWRITE
def keyboardPress(event):
    global inGame
    if debugMode:
        print(f"Key {event.name} pressed, event type: {event.event_type}")
    if event.event_type == "down":
        for i in keymap:
            if event.name == i:
                index, mode, description = keymap.get(i, 0).split(".")
                if mode == "default" or mode == "multiplayer" and inGame == False:
                    startTask(mode, int(index))
                    inGame = True
                elif mode == "custom" and inGame == False:
                    pass
                elif mode == "nextpage":
                    ShortcutGUI.nextPage()
                elif mode == "quit":
                    quitGame()
                    inGame = False

#TODO fix this class
#BROKEN
class EditCustomTaskGUI(ctk.CTkToplevel):
    def __init__(self, *args, fg_color = None, **kwargs):
        super().__init__(*args, fg_color=fg_color, **kwargs)
        self.geometry("400x600+750+75")
        print("Custom Task GUI opened")
        self.title("Edit Custom Task")

        # TODO REMAKE THIS SYSTEM TO BE MODULAR

        buttonCountCustom = keymapCustom.__len__()
        for i in range(buttonCountCustom): # make corresponding amount of buttons
            self.index = ctk.CTkButton(self, text=f"{i}", width=50, height=50, command=lambda i=i: self.ButtonClick(i))
            self.text = ctk.CTkButton(self, text=f"{i}", height=50, command=lambda i=i: self.ButtonClick(i))

            self.text.grid(row=i+1, column=1, padx=10, pady=10)
            self.index.grid(row=i+1, column=0, padx=10, pady=10)

            for key, value in keymapCustom.items(): # loop through each keymap item and check if it matches index
                if value.split(".")[1] == "Aircraft" and i == list(keymapCustom.keys()).index(key):
                    self.index.configure(text=f"{key}")
                    self.text.configure(text=f"Aircraft Selection")
                if value.split(".")[1] == "Scenery" and i == list(keymapCustom.keys()).index(key):
                    self.index.configure(text=f"{key}")
                    self.text.configure(text=f"Scenery Selection")
                if value.split(".")[1] == "Weather" and i == list(keymapCustom.keys()).index(key):
                    self.index.configure(text=f"{key}")
                    self.text.configure(text=f"Weather Selection")
                if value.split(".")[1] == "Extra" and i == list(keymapCustom.keys()).index(key):
                    self.index.configure(text=f"{key}")
                    self.text.configure(text=f"Extra options")
                if value.split(".")[1] == "Exit" and i == list(keymapCustom.keys()).index(key):
                    self.index.configure(text=f"{key}")
                    self.text.configure(text=f"Exit Custom Task Menu")

                if debugMode:
                    print("button made")
        #startTask("custom", 0)
    
    def ButtonClick(self, index):
        print(f"Custom Task Button {index} clicked")
        for key, value in keymapCustom.items():
            if list(keymapCustom.keys()).index(key) == index:
                type = value.split(".")[1]
                if type == "Scenery":
                    print("Scenery selection pressed")
                    startTask("custom", 0)
                    self.close()
                elif type == "Aircraft":
                    print("Aircraft selection pressed")
                    startTask("custom", 1)
                    self.close()
                elif type == "Weather":
                    print("Weather selection pressed")
                    startTask("custom", 2)
                    self.close()
                elif type == "Extra":
                    print("Extra options pressed")
                    startTask("custom", 3)
                    self.close()
                elif type == "Exit":
                    print("Exit pressed")
                    self.close()
                

    def close(self):
        self.destroy()
        print('Custom Task GUI closed.')

# GUI for shortcuts
class ShortcutGUI(ctk.CTkToplevel):
    def __init__(self):
        super().__init__()
        self.geometry(f"400x{buttonCount*60+15}+100+25")
        self.title("VEZC Condor Simulator")
        #self.resizable(False, False)
        self.resizable(True, True)

        #Frame
        self.buttonFrame = ctk.CTkFrame(self)
        self.buttonFrame.grid(row=1, column=0, padx=5, pady=(5,5), sticky="nsw")

        #Title Label
        self.title_label = ctk.CTkLabel(self, text="Launch Task", font=("Arial", 16, "bold"))
        self.title_label.grid(row=0, column=0, padx=10, pady=(5,5), sticky="nsw")
        
        if autoStart:
            startTask("default", 0)

        self.buttons = []
        if not inGame:
            for i in range(buttonCount):
                blankIMG = Image.new("RGBA", (400,400), (0,0,0,0)) # create blank image for button
                self.blankCTKIMG = ctk.CTkImage(light_image=blankIMG, size=(400,30))

                self.indexBtn = ctk.CTkButton(self.buttonFrame, text=f"{i+1}", width=50, height=50, command=lambda i=i: self.button_click(i))
                self.btn = ctk.CTkButton(self.buttonFrame, text="", width=200, height=50, command=lambda i=i: self.button_click(i), image=self.blankCTKIMG, fg_color="transparent")
                self.description = ctk.CTkLabel(self.buttonFrame, text=f"", width=200, height=50, compound="left", anchor="w", justify="left", wraplength=100)

                self.description.grid(row=i+1, column=2, padx=0, pady=0)
                self.indexBtn.grid(row=i+1, column=0, padx=5, pady=0)
                self.btn.grid(row=i+1, column=1, padx=5, pady=0)

                #button text data backup (for if it fails)
                if i <= buttonCount - 1:
                    name = gatherFileNameFPLN(i)
                    self.btn.configure(text=f"{name}")

                self.MissionLOC = os.path.join(BASE_DIR, "assets", "MISSION.png")
                img = Image.open(self.MissionLOC)
                draw = ImageDraw.Draw(img)
                
                self.textcolor = (50,50,50)
                draw.text((0,0), "", font=Arialfont, fill=(255,255,255)) # backup text

                for key, value in keymap.items(): # find button and change it to right index
                    if value.split(".")[1] == "default" and i == list(keymap.keys()).index(key):
                        self.indexBtn.configure(text=f"{int(key)}")
                        draw.text((10,10), f"{gatherFileNameFPLN(i).replace(".fpl", "")}", font=Arialfont, fill=self.textcolor)
                        #self.btn.configure(text=f"{gatherFileNameFPLN(i)}")
                        self.description.configure(text=f"{value.split(".")[2]}")
                    
                    elif value.split(".")[1] == "nextpage" and i == list(keymap.keys()).index(key):
                        self.indexBtn.configure(text=f"{key}")
                        #self.btn.configure(text="Next Page")
                        draw.text((10,10), "Next Page", font=Arialfont, fill=self.textcolor)
                    
                    elif value.split(".")[1] == "custom" and i == list(keymap.keys()).index(key):
                        #custom image
                        self.MissionLOC = os.path.join(BASE_DIR, "assets", "CUSTOMMISSION.png")
                        img = Image.open(self.MissionLOC)
                        draw = ImageDraw.Draw(img)

                        self.indexBtn.configure(text=f"{key}")
                        #self.btn.configure(text="Custom Task")
                        draw.text((10,10), "Custom Task", font=Arialfont, fill=(255,255,255))

                    elif value.split(".")[1] == "multiplayer" and i == list(keymap.keys()).index(key):
                        #custom image
                        self.MissionLOC = os.path.join(BASE_DIR, "assets", "MULTIPLAYERMISSION.png")
                        img = Image.open(self.MissionLOC)
                        draw = ImageDraw.Draw(img)

                        self.indexBtn.configure(text=f"{key}")
                        #self.btn.configure(text=f"Multiplayer {value.split('.')[0]}")
                        draw.text((10,10), f"Multiplayer {value.split('.')[0]}", font=Arialfont, fill=self.textcolor)
                    
                    elif value.split(".")[1] == "quit" and i == list(keymap.keys()).index(key):
                        self.indexBtn.configure(text=f"{key}")
                        #self.btn.configure(text="Quit Condor")
                        draw.text((10,10), "Quit Condor", font=Arialfont, fill=self.textcolor)
                    
                    elif value.split(".")[1] == "VR" and i == list(keymap.keys()).index(key):
                        self.indexBtn.configure(text=f"{key}")
                        #self.btn.configure(text="Toggle Vr Mode")
                        draw.text((10,10), "Toggle Vr Mode", font=Arialfont, fill=self.textcolor)
                
                self.MissionIMG = ctk.CTkImage(light_image=img, size=(200,50)) # convert to ctk image
                self.btn.configure(image=self.MissionIMG, text="") # set button image

                self.buttons.append(self.indexBtn)
                self.buttons.append(self.btn)
                self.buttons.append(self.description)
                
                if debugMode:
                    print(f"Button {i} added to GUI")
                    print(buttonCount)
        if debugMode:
            #print(pag.position())
            #x, y = pag.position()
            #print(pag.pixel(x, y))
            pass
    
    # default button click function
    def button_click(self, index):
        if debugMode:
            print("button click", index)
        global page
        for key, value in keymap.items(): # for each item in keymap get key and value
            if list(keymap.keys()).index(key) == index: # if match an index
                print(f"Key {key} pressed")
                type = value.split(".")[1]
                index = int(value.split(".")[0]) - 2

                if type == "default":
                    print( index, page, DefaultMissionCount)
                    print(f"Starting default task at index {index + DefaultMissionCount * page}")
                    startTask("default", index + DefaultMissionCount * page)
                elif type == "custom":
                    print(f"Starting custom task at index {index}")
                    self.customtask = EditCustomTaskGUI(self)
                elif type == "multiplayer":
                    print(f"Starting multiplayer task at index {index+2}")
                    startTask("multiplayer", index)
                elif type == "nextpage":
                    print("Next page pressed")
                    page += 1
                    self.nextPage()
                elif type == "quit":
                    print("Quit pressed")
                    quitGame()
                elif type == "VR":
                    print("VR mode pressed")
                    startVRMode()

    def nextPage(self):
        global DefaultMissionCount
        DefaultMissionCount = 0
        for key, value in keymap.items():
            if value.split(".")[1] == "default":
                DefaultMissionCount += 1

        for i in range(len(self.buttons)):
            if i % 3 == 0:
                indexBtn = self.buttons[i-3]
                btn = self.buttons[i - 2]
                description = self.buttons[i - 1]
                index = i // 3 - 1
            
                self.MissionLOC = os.path.join(BASE_DIR, "assets", "MISSION.png")
                img = Image.open(self.MissionLOC)
                draw = ImageDraw.Draw(img)
                
                for key, value in keymap.items():
                    if value.split(".")[1] == "default" and index == list(keymap.keys()).index(key):
                        indexBtn.configure(text=f"{index}")
                        draw.text((10,10), f"{gatherFileNameFPLN(index + DefaultMissionCount * page).replace(".fpl", "")} ", font=Arialfont, fill=self.textcolor)
                        description.configure(text=f"{value}")
                        self.MissionIMG = ctk.CTkImage(light_image=img, size=(200,50)) # convert to ctk image
                        btn.configure(image=self.MissionIMG, text="", command=lambda i=index: self.button_click(i)) # set button image 

                draw.text((0,0), "", font=Arialfont, fill=(255,255,255)) # backup text
        print(page, DefaultMissionCount)
                
    def close(self):
        self.destroy()
        print('Shortcut GUI closed.')

# TODO customm instruments for each aircraft 
class InstrumentsGUI(ctk.CTkToplevel):
    def __init__(self):
        super().__init__()
        if debugMode == True:
            self.geometry(f"{SizeInstrument1X}x{SizeInstrument1Y}+{Instrument1X}+{Instrument1Y}")
        else:
            self.geometry(f"{SizeInstrument1X}x{SizeInstrument1Y}+{Instrument1X-1920}+{Instrument1Y}")
            self.overrideredirect(True)
        self.title("VEZC Instrument Panel")
        self.resizable(False, False)

        self.canvas = tk.Canvas(self, width=SizeInstrument1X, height=SizeInstrument1Y, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        
        self.AirspeedBackground = Image.open("C:\\Condor3\Gauges\speed-face.bmp").convert("RGBA")
        self.AirspeedNeedle = Image.open(os.path.join(BASE_DIR, "assets", "airspeed-needle-1.png")).convert("RGBA")
        self.AltitudeBackground = Image.open("C:\\Condor3\Gauges\height-face.bmp").convert("RGBA")
        self.AltitudeNeedle = Image.open(os.path.join(BASE_DIR, "assets", "altitude-needle-1.png"))
        self.AltitudeNeedle2 = Image.open(os.path.join(BASE_DIR, "assets", "altitude-needle-2.png"))
        self.MechVarioBackground = Image.open("C:\\Condor3\Gauges\Vario-face.bmp").convert("RGBA").resize((512,512))
        self.MechVarioNeedle = Image.open(os.path.join(BASE_DIR, "assets", "mechvario-needle-1.png"))
        self.EvarioBackground = Image.open("C:\\Condor3\Gauges\evario-face.bmp").convert("RGBA").resize((512,512))
        self.EvarioNeedle = Image.open(os.path.join(BASE_DIR, "assets", "evario-needle-1.png"))
        self.EvarioTextLayer = Image.new("RGBA", (512,512), (0,0,0,0))

        self.LXCapture = Image.new("RGB", (Positions["LXPreSizeX"], Positions["LXPreSizeY"]), (0,0,0))
        self.LXPhoto = ImageTk.PhotoImage(self.LXCapture)
        self.LXImage = self.canvas.create_image(Positions["LXPreX"], Positions["LXPreY"], anchor="nw", image=self.LXPhoto)

        self.Airspeed = Image.new("RGBA", (512,512), (0,0,0,0))
        self.AirspeedPhoto = ImageTk.PhotoImage(self.Airspeed)
        self.AirspeedImage = self.canvas.create_image(Positions["AirspeedX"], Positions["AirspeedY"], anchor="nw", image=self.AirspeedPhoto)

        self.Altitude = Image.new("RGBA", (512,512), (0,0,0,0))
        self.AltitudePhoto = ImageTk.PhotoImage(self.Altitude)
        self.AltitudeImage = self.canvas.create_image(Positions["AltitmeterX"], Positions["AltitmeterY"], anchor="nw", image=self.AltitudePhoto)

        self.MechVario = Image.new("RGBA", (512,512), (0,0,0,0))
        self.MechVarioPhoto = ImageTk.PhotoImage(self.MechVario)
        self.MechVarioImage = self.canvas.create_image(Positions["MechanicalVarioX"], Positions["MechanicalVarioY"], anchor="nw", image=self.MechVarioPhoto)

        self.Evario = Image.new("RGBA", (512,512), (0,0,0,0))
        self.EvarioPhoto = ImageTk.PhotoImage(self.Evario)
        self.EvarioImage = self.canvas.create_image(Positions["EvarioX"], Positions["EvarioY"], anchor="nw", image=self.EvarioPhoto)

        self.logicLoop()

    def UpdateInstruments(self):
        # LX CAPTURE
        hwndString = win32gui.FindWindow(None, "LXSim v9.0.24")
        if hwndString:
            left = int(Positions["LXPreSizeX"]/15+5)
            upper = int(Positions["LXPreSizeY"]/8)
            width = int(left + 480)
            height = int(upper + 640)
            LXImg = ImageGrab.grab(window=hwndString) #capture window
            self.LXPhoto.paste(LXImg)

        # AIRSPEED
        AirspeedImg = self.AirspeedNeedle.rotate(self.AirspeedNeedleValue, resample=Image.NEAREST, center=(256,256))
        self.Airspeed.paste(self.AirspeedBackground)
        self.Airspeed.paste(AirspeedImg, (0,0), AirspeedImg)
        self.AirspeedPhoto.paste(self.Airspeed)

        # ALTITUDE
        AltitudeImg1 = self.AltitudeNeedle.rotate(self.AltitudeNeedleValue, resample=Image.NEAREST, center=(256,256))
        AltitudeImg2 = self.AltitudeNeedle2.rotate(self.AltitudeNeedleValue/10, resample=Image.NEAREST, center=(256,256))
        self.Altitude.paste(self.AltitudeBackground)
        self.Altitude.paste(AltitudeImg1, (0,0), AltitudeImg1)
        self.Altitude.paste(AltitudeImg2, (0,0), AltitudeImg2)
        self.AltitudePhoto.paste(self.Altitude)

        # MECHANICAL VARIO
        MechVarioImg = self.MechVarioNeedle.rotate(self.MechVarioNeedleValue, resample=Image.NEAREST, center=(256,256))
        self.MechVario.paste(self.MechVarioBackground)
        self.MechVario.paste(MechVarioImg, (0,0), MechVarioImg)
        self.MechVarioPhoto.paste(self.MechVario)

        # EVARIO
        EvarioImg = self.EvarioNeedle.rotate(self.EvarioNeedleValue, resample=Image.NEAREST, center=(256,256))
        draw = ImageDraw.Draw(self.EvarioTextLayer)
        draw.rectangle((0, 0, 512, 512), fill=(0, 0, 0, 0))
        draw.text((256-80,256-70), f"{round((-self.MechVarioNeedleValue-90) * 5/140, 1)} m/s", font=ArialfontSmall, fill=(255,255,255))
        draw.text((256-80,256), f"{round(self.EvarioIntegrator, 1)} m/s", font=ArialfontSmall, fill=(255,255,255))
        self.Evario.paste(self.EvarioBackground)
        self.Evario.paste(EvarioImg, (0,0), EvarioImg)
        self.Evario.paste(self.EvarioTextLayer, (0,0), self.EvarioTextLayer)
        self.EvarioPhoto.paste(self.Evario)

    def logicLoop(self):
        global InitValues
        data = getUDPData()

        if data != None:
            self.AirspeedNeedleValue = float(data["airspeed"]) / (195/3.6) * -360
            self.AltitudeNeedleValue = float(data["altitude"]) / 1000 * -360
            self.EvarioNeedleValue = -90 + float(data["evario"]) / 5 * -120
            self.EvarioIntegrator = float(data["integrator"])
            self.MechVarioNeedleValue = -90 + float(data["nettovario"]) / 5 * -140
        elif InitValues == True:
            self.AirspeedNeedleValue = 0
            self.AltitudeNeedleValue = 0
            self.EvarioNeedleValue = -90
            self.EvarioIntegrator = 0
            self.MechVarioNeedleValue = -90
            InitValues = False

        self.UpdateInstruments()
        self.after(10, self.logicLoop)

class InstrumentMirrorGUI(ctk.CTkToplevel):
    def __init__(self):
        super().__init__()
        if debugMode == True:
            self.geometry(f"{SizeInstrument2X}x{SizeInstrument2Y}+{Instrument2X}+{Instrument2Y}")
        else:
            self.geometry(f"{SizeInstrument2X}x{SizeInstrument2Y}+{Instrument2X-1920}+{Instrument2Y}")
            self.overrideredirect(True)
        self.title("VEZC Instrument Panel Mirror")
        self.resizable(False, False)

        self.canvas = tk.Canvas(self, width=SizeInstrument2X, height=SizeInstrument2Y, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        
        self.AirspeedBackground = InstrumentsGUI().AirspeedBackground
        self.AirspeedNeedle = InstrumentsGUI().AirspeedNeedle
        self.AltitudeBackground = InstrumentsGUI().AltitudeBackground
        self.AltitudeNeedle = InstrumentsGUI().AltitudeNeedle
        self.AltitudeNeedle2 = InstrumentsGUI().AltitudeNeedle2
        self.MechVarioBackground = InstrumentsGUI().MechVarioBackground
        self.MechVarioNeedle = InstrumentsGUI().MechVarioNeedle
        self.EvarioBackground = InstrumentsGUI().EvarioBackground
        self.EvarioNeedle = InstrumentsGUI().EvarioNeedle
        self.EvarioTextLayer = Image.new("RGBA", (512,512), (0,0,0,0))

        self.LXCapture = Image.new("RGB", (Positions["LXPreSizeX2"], Positions["LXPreSizeY2"]), (0,0,0))
        self.LXPhoto = ImageTk.PhotoImage(self.LXCapture)
        self.LXImage = self.canvas.create_image(Positions["LXPreX2"], Positions["LXPreY2"], anchor="nw", image=self.LXPhoto)

        self.Airspeed = Image.new("RGBA", (512,512), (0,0,0,0))
        self.AirspeedPhoto = ImageTk.PhotoImage(self.Airspeed)
        self.AirspeedImage = self.canvas.create_image(Positions["AirspeedX2"], Positions["AirspeedY2"], anchor="nw", image=self.AirspeedPhoto)

        self.Altitude = Image.new("RGBA", (512,512), (0,0,0,0))
        self.AltitudePhoto = ImageTk.PhotoImage(self.Altitude)
        self.AltitudeImage = self.canvas.create_image(Positions["AltitmeterX2"], Positions["AltitmeterY2"], anchor="nw", image=self.AltitudePhoto)

        self.MechVario = Image.new("RGBA", (512,512), (0,0,0,0))
        self.MechVarioPhoto = ImageTk.PhotoImage(self.MechVario)
        self.MechVarioImage = self.canvas.create_image(Positions["MechanicalVarioX2"], Positions["MechanicalVarioY2"], anchor="nw", image=self.MechVarioPhoto)

        self.Evario = Image.new("RGBA", (512,512), (0,0,0,0))
        self.EvarioPhoto = ImageTk.PhotoImage(self.Evario)
        self.EvarioImage = self.canvas.create_image(Positions["EvarioX2"], Positions["EvarioY2"], anchor="nw", image=self.EvarioPhoto)


    def UpdateInstruments(self):
        # LX CAPTURE
        hwndString = win32gui.FindWindow(None, "LXSim v9.0.24")
        if hwndString:
            left = int(Positions["LXPreSizeX2"]/15+5)
            upper = int(Positions["LXPreSizeY2"]/8)
            width = int(left + 480)
            height = int(upper + 640)
            LXImg = ImageGrab.grab(window=hwndString) #capture window
            self.LXPhoto.paste(LXImg)

        # AIRSPEED
        AirspeedImg = self.AirspeedNeedle.rotate(self.AirspeedNeedleValue, resample=Image.NEAREST, center=(256,256))
        self.Airspeed.paste(self.AirspeedBackground)
        self.Airspeed.paste(AirspeedImg, (0,0), AirspeedImg)
        self.AirspeedPhoto.paste(self.Airspeed)

        # ALTITUDE
        AltitudeImg1 = self.AltitudeNeedle.rotate(self.AltitudeNeedleValue, resample=Image.NEAREST, center=(256,256))
        AltitudeImg2 = self.AltitudeNeedle2.rotate(self.AltitudeNeedleValue/10, resample=Image.NEAREST, center=(256,256))
        self.Altitude.paste(self.AltitudeBackground)
        self.Altitude.paste(AltitudeImg1, (0,0), AltitudeImg1)
        self.Altitude.paste(AltitudeImg2, (0,0), AltitudeImg2)
        self.AltitudePhoto.paste(self.Altitude)

        # MECHANICAL VARIO
        MechVarioImg = self.MechVarioNeedle.rotate(self.MechVarioNeedleValue, resample=Image.NEAREST, center=(256,256))
        self.MechVario.paste(self.MechVarioBackground)
        self.MechVario.paste(MechVarioImg, (0,0), MechVarioImg)
        self.MechVarioPhoto.paste(self.MechVario)

        # EVARIO
        EvarioImg = self.EvarioNeedle.rotate(self.EvarioNeedleValue, resample=Image.NEAREST, center=(256,256))
        draw = ImageDraw.Draw(self.EvarioTextLayer)
        draw.rectangle((0, 0, 512, 512), fill=(0, 0, 0, 0))
        draw.text((256-80,256-70), f"{round((-self.MechVarioNeedleValue-90) * 5/140, 1)} m/s", font=ArialfontSmall, fill=(255,255,255))
        draw.text((256-80,256), f"{round(self.EvarioIntegrator, 1)} m/s", font=ArialfontSmall, fill=(255,255,255))
        self.Evario.paste(self.EvarioBackground)
        self.Evario.paste(EvarioImg, (0,0), EvarioImg)
        self.Evario.paste(self.EvarioTextLayer, (0,0), self.EvarioTextLayer)
        self.EvarioPhoto.paste(self.Evario)
keyboard.hook(keyboardPress)

# start the GUI and main logic loop
# logic first to not get stuck in gui loop
class initwindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("1x1")
        self.title("VEZC Condor Simulator")
        self.resizable(False, False)

        self.shortcutgui = ShortcutGUI()
        self.instrumentgui = InstrumentsGUI()
        self.instrumetnMirror = InstrumentMirrorGUI()

mainwindow = initwindow().mainloop()