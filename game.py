# Imports
import tkinter as tk
import sv_ttk
import time
import turtle
import random

from tkinter import ttk
from tkinter import messagebox
from tkinter import StringVar

# Line of code from Google AI
from tkinter import *

# Window setup

# Root (Control Panel)
root = tk.Tk()
root.title("Control Panel")
root.minsize(400, 100)

# Map window
map_window = tk.Toplevel(root)
map_window.title("Satellite Image")
map_window.minsize(600, 600)
canvas = tk.Canvas(map_window, width=500, height=500)
window = turtle.TurtleScreen(canvas)
window.bgcolor("light grey")
window.tracer(0)


# Set theme
sv_ttk.set_theme("dark") 


### === Vars ===

## -- Text --

# Title Font
TITLE=("Arial", 15, "bold")

# Body Font
TEXT=("Arial", 10)

# Smaller font
SMALL_TEXT=("Arial", 9)

## -- Progress bar --

# Progress bar var
prog_value = 0

# Progress bar loading boolean
is_loading = False

## -- Population --

# Population var
pop = random.randint(50000, 1000000)

# Density var
density = pop/100000000


## -- Control Panel --

# List of nuke coordinates
nuked_spots = []

# Coordinates location on click boolean
location_click_bool = False

## -- Turtle --

# Image register
window.register_shape("building_1V4.png")

# Build without check
# Used for the first building built
build_without_check = True

# Screen Measurements
canvas_width = 500
canvas_height = 500

# Plane
planes = []

## -- FPS --
FPS = 240

## -- Wait --
# Is it finished animating?
wait_for_finish = False

### {========== Control Panel ==========}


## -- Placeholder functions --
# Placeholder funcs from https://stackoverflow.com/questions/63651586/adding-placeholders-to-tkinter-entry-widget-in-a-procedural-way

def remove_placeholder(event):
    """Remove placeholder text, if present"""
    placeholder_text = getattr(event.widget, "placeholder", "") 
    if placeholder_text and event.widget.get() == placeholder_text:
        event.widget.delete(0, "end")

def add_placeholder(event):
    """Add placeholder text if the widget is empty"""
    placeholder_text = getattr(event.widget, "placeholder", "")
    if placeholder_text and event.widget.get() == "":
        event.widget.insert(0, placeholder_text)

def init_placeholder(widget, placeholder_text):
    widget.placeholder = placeholder_text
    if widget.get() == "":
        widget.insert("end", placeholder_text)

    # set up a binding to remove placeholder text
    widget.bind("<FocusIn>", remove_placeholder)
    widget.bind("<FocusOut>", add_placeholder)

# Line 125 written by Google AI
def on_type_change(*args):
    """
    (*args) --> None
    Changes the UI to fit the needs of the strike type
    """

    # Get strike type variable
    strike_type = type_chose.get()

    # Nuke
    if strike_type == "Nuke":
        size_entry.grid(row=1, column=1, padx=15, pady=5)
        ycoords_label.grid(row=1, column=0)
        ycoords_entry.grid(row=1, column=1, padx=5)
        coords_frame.place(x=22, y=70)

    # Stab
    elif strike_type == "Stab":
        size_entry.grid_forget()
        ycoords_label.grid(row=1, column=0)
        ycoords_entry.grid(row=1, column=1, padx=5)

        coords_frame.place(x=22, y=70)

   # Airstrikes     
    elif strike_type == "Airstrikes":
        size_entry.grid_forget()

        # X coords
        ycoords_entry.grid_forget()
        ycoords_label.grid_forget()

        coords_frame.place(x=24, y=70)

    # Otherwise, change nothing
    else:
        pass

## -- Coordinates onclick --

# Funcs from stack overflow (I altered it)
def report_coords(event):
    """
    (event) --> None
    Based on where the mouse clicks, it changes the coordinates of the X and Y entries
    """
    if location_click_bool == True:
        """
        Updates the label text with the x and y coordinates of the click event.
        """
        
        # event.x and event.y contain the coordinates relative to the canvas
        coords_text = f"Clicked at X={event.x}, Y={event.y}"

        xcoords_entry.delete(0, tk.END)
        xcoords_entry.insert(event.x, f"{event.x}")
        ycoords_entry.delete(0, tk.END)
        ycoords_entry.insert(event.y, f"{event.y}")
    
def location_click():
    """
    () -> None
    location_click_bool = True means any click on the canvas sends information
    back to xcoord and ycoord entries
    """
    global location_click_bool

    # If off
    if location_click_bool == False:
        location_click_bool = True
        on_off_label["text"] = "Target: On"
        canvas.bind("<Button-1>", report_coords)

    # If On
    elif location_click_bool == True:
        location_click_bool = False
        on_off_label["text"] = "Target: Off"

# Creates a building for every 8928 people
build_num = round(pop//8928)

def possible_spots_maker():
    """
    () --> List of [ints, ints]
    
    Creates all the available spots a building can generate for the building maker
    """

    # Borders
    x = -225
    y = -200

    # Possible spots
    possible_spots = []

    # Loop for the y plane
    for y_times in range(7):

        # Loop for the x plane
        for x_times in range(16):

            # Appends the coordinate where a building can be built
            possible_spots.append([x, y])

            # Moves the x up
            x += 30

        # Moves the y up
        y += 66

        # Resets the x
        x = -225

    return possible_spots

# List of possible spots a building can generate
possible_spots = possible_spots_maker()        

def building_maker():    
    """
    () -> Turtle

    Returns the building object and its random location between -225 x and -200 y

    """

    # Possible spots
    global possible_spots

    # All the possible spots
    full_coords = random.choice(possible_spots)

    # Remove the spot so buildings cant overlap each other
    possible_spots.remove(full_coords)

    # Creates the building
    build = turtle.RawTurtle(window)
    build.shape("building_1V4.png")

    # Moves it to its location
    build.penup()
    build.speed(0)
    x = full_coords[0]
    y = full_coords[1]
    build.goto(x, y)

    return build, [x, y]

# List of buildings (the turtle and their coordinates)
build_list = []

# Loop through all the buildings that CAN be created until they are created
for _ in range(build_num):
    build_list.append(building_maker())

## -- Kill Updaters --

def kill_reducer(nuked_spots, size, x, y):
    """
    (list of ints, int, int, int) --> Boolean
    Kills those who arent in the building but in a reduced rate. Exclusive for nukes.
    """

    # Goes through all the already nuked spots
    for spot in nuked_spots:

        # Checking the y
        checking_y = False

        # If x and y are matching
        matching = 0

        # Goes through all the nuked spots and checks if its nuking the same spot
        for coord in spot:
            # Checking y
            if coord - size + 0.65*size < x < coord + size - 0.65*size and checking_y == False:
                matching += 1

            # Checking y
            elif coord - size + 0.65*size < y < coord + size - 0.65*size:
                matching += 1

            # If it does, return False (meaning reduced killing)
            if matching == 2:
                return False

            checking_y = True

    # Otherwise, return True (meaning full kill strength)
    return True

def destroy_manager(size, x, y, kill, strike_type):
    # Population
    global pop
    """
    (list, int, int, int) -> None
    Destroys all buildings inside the blast radius
    """

    # Radius formula
    radius = size / 2

    for spot in build_list:
        build_turtle = spot[0]
        
        # Formulas by Google AI
        bx, by = spot[1]
        
        dx = bx - x
        dy = by - y
        distance = (dx ** 2 + dy ** 2) ** 0.5

        # If its inside the blast radius, destroy buildings inside and kill
        if distance <= radius:
            build_turtle.hideturtle()
            pop -= random.randint(8900, 8930)

        # If it's nuke, do extra damage
        if strike_type == "Nuke":

            # Kill with full strength
            if kill == True:
                pop -= round(random.randint(10,100)*size*density//800)

            # Kill with less strength
            else:
                pop -= round(random.randint(1, 10)*size*density//2000)

        # Set population to 0 if it goes to the negatives
        if pop < 0:
            pop = 0

        # Update population
        pop_label["text"] = f"Population: {pop}"
            

def plane_maker(x):
    """
    (int) --> turtle, int

    Creates a bomber plane and moves it through the canvas. All for visual effects.
    """
    
    # Creates the plane
    plane = turtle.RawTurtle(window)

    # Moves plane to location
    plane.hideturtle()
    plane.penup()
    y = random.randint(-350, -275) # Choses a random y position to create unpredicability and variety
    plane.goto(x, y)

    # Angles plane
    plane.setheading(90)

    # Shows plane
    plane.showturtle()

    # Moves plane forward
    for step in range(90):
        plane.forward(10)
        window.update()
        time.sleep(1/FPS)

    return plane, y


def air_bomb_anim(x, spots, plane):
    """
    (int, list of ints, turtle)
    Responsible for the animation and the destruction of the bombings from the airstrikes
    """
    # Frames
    frames = [
        "strike_1.png", "strike_2.png", "strike_3.png", "strike_4.png",
        "strike_5.png", "strike_6.png", "strike_7.png", "strike_8.png",
        "strike_9.png", "strike_10.png", "strike_11.png", "strike_12.png",
        "strike_13.png", "strike_14.png"
    ]

    # Animation function
    def animation(spot):
        # Converts it into turtle coordinates
        global canvas_height
        turtle_spot = canvas_height / 2 - spot

        # Registers all the frames
        for frame in frames:
            window.register_shape(frame)
            window.update()
            time.sleep(1/FPS)

        frame_index = 0

        # Hide turtle
        plane.hideturtle()
        
        # Move explosion animation to inputed coordinates
        explosion = turtle.RawTurtle(window)

        explosion.hideturtle()
        explosion.penup()
        explosion.goto(x, spot)

        # Checks the destroyer manager if it destroyed any buildings 
        destroy_manager(85, x, float(spot), False, "Airstrikes")

        # Show turtle
        explosion.showturtle()
        
        # Animator func
        def animate():
            nonlocal frame_index
            if frame_index < len(frames):
                explosion.shape(frames[frame_index])
                frame_index += 1
                window.update()
                time.sleep(1/FPS)
                window.ontimer(animate, 100)
        
        animate()
        
    # If the bombing goes over the canvas, do not waste time registering the animation
    for spot in spots:
        if spot > canvas_height//2:
            break
        else:
            animation(spot)

def news_manager():
    """
    () -- > None
    Creates pop ups of news articles. Solely for details.
    """
    # Responsible for which news article pops up
    news_chance = random.randint(1, 4)

    # Creates Window
    news_window = tk.Toplevel(root)
    news_window.title("News")
    news_window.minsize(500, 150)

    # UN
    if news_chance == 1:
        heading_frame = tk.Frame(news_window)
        heading_label = tk.Label(heading_frame, text="Emproean News Network", font=TITLE)
        heading_label.pack()
        heading_frame.pack(pady=20)

        story_frame = tk.Frame(news_window)
        story_label = tk.Label(story_frame, text="Due to the recent attacks, the UN is threatening to issue a statement!", font=TEXT)
        story_label.pack()
        story_frame.pack(pady=10)

    # Concerns
    if news_chance == 2:
        heading_frame = tk.Frame(news_window)
        heading_label = tk.Label(heading_frame, text="ANDONES BROADCASTING CHANNEL", font=TITLE)
        heading_label.pack()
        heading_frame.pack(pady=20)

        story_frame = tk.Frame(news_window)
        story_label = tk.Label(story_frame, text="The recent attacks creating concern among the international world.", font=TEXT)
        story_label.pack()
        story_frame.pack(pady=10)

    # Evacuation
    if news_chance == 3:
        heading_frame = tk.Frame(news_window)
        heading_label = tk.Label(heading_frame, text="THE MINISTRY OF PRESS", font=TITLE)
        heading_label.pack()
        heading_frame.pack(pady=20)

        story_frame = tk.Frame(news_window)
        story_label = tk.Label(story_frame, text="The government informs their citizens to evacuate the city.", font=TEXT)
        story_label.pack()
        story_frame.pack(pady=10)

    # Conspiracy
    if news_chance == 4:
        heading_frame = tk.Frame(news_window)
        heading_label = tk.Label(heading_frame, text="THE KELON TIMES", font=TITLE)
        heading_label.pack()
        heading_frame.pack(pady=20)

        story_frame = tk.Frame(news_window)
        story_label = tk.Label(story_frame, text="'The attacks we see online are set up by the government to justify their war goals over Sanchony' - Random guy", font=TEXT)
        story_label.pack()
        story_frame.pack(pady=10)


## -- Launch function --

def launch(x, y, strike_type, size):
    global canvas_height
    global canvas_width
    """
    (int, int, str, int) --> None
    
    Fires an atttack based on the strike type with its severity depending on the size. Responsible for the animation (sometimes)
    when fired
    """
    
    # Global vars
    global pop
    global density
    global nuked_spots
    global wait_for_finish
    
    # Killing var
    kill = False

    # Regular coords to turtle coords converter
    turtle_x = x - canvas_width / 2
    turtle_y = canvas_height / 2 - y

    # Animations processing...
    wait_for_finish = True
    
    ## -- Nuke ---
    if strike_type == "Nuke":
        # Turtle var
        explosion = turtle.RawTurtle(window)

        # Check if it kills with full strength or reduced
        kill = kill_reducer(nuked_spots, size, x, y)

        # Frames
        frames = [
            "nuke_1.png", "nuke_2.png", "nuke_3.png", "nuke_4.png",
            "nuke_5.png", "nuke_6.png", "nuke_7.png", "nuke_8.png",
            "nuke_9.png", "nuke_10.png", "nuke_11.png", "nuke_12.png",
            "nuke_13.png", "nuke_14.png"
        ]

        # Frame register
        # From Google AI
        for frame in frames:
            window.register_shape(frame)
            window.update()
            time.sleep(1/FPS)

        frame_index = 0

        # Move turtle to inputed coordinates
        explosion.hideturtle()
        explosion.penup()
        explosion.goto(turtle_x, turtle_y)
        explosion.showturtle()

        # Show the blast
        explosion.pendown()
        explosion.pencolor("LemonChiffon4")
        explosion.pensize(size//3)
        explosion.forward(0.1)
        window.update()
        time.sleep(1/FPS)
        
        # Animator function
        # Assisted with Google AI
        def animate():
            nonlocal frame_index
            if frame_index < len(frames):
                explosion.shape(frames[frame_index])
                
                frame_index += 1
                window.ontimer(animate, 100)  # 100 ms per frame
                window.update()
                time.sleep(1/FPS)
                
        # Call destroy func
        destroy_manager(size, turtle_x, turtle_y, kill, strike_type)
        
        # Store the coordinates of the nuke spots
        nuked_spots.append([x, y])

        animate()

    ## -- Stab --
    elif strike_type == "Stab":

        # Create a set size value
        size = 70
        
        # Turtle var
        explosion = turtle.RawTurtle(window)

        # Frames
        frames = ["laser_1.png", "laser_2.png", "laser_3.png", "laser_4.png",
                  "laser_4A.png", "laser_4B.png", "laser_4C.png", "laser_4D.png",
                  "laser_4E.png", "laser_5.png", "laser_6.png", "laser_7.png",
                  "laser_8.png", "laser_9.png", "laser_10.png", "laser_11.png",
                  "laser_12.png", "laser_13.png" 
                  ]

        # Frame register
        for frame in frames:
            window.register_shape(frame)
            window.update()
            time.sleep(1/FPS)

        frame_index = 0

        # Move turtle
        explosion.hideturtle()
        explosion.penup()
        explosion.goto(turtle_x, turtle_y)
        explosion.showturtle()
        window.update()
        time.sleep(1/FPS)

        # Animator func
        def animate():
            nonlocal frame_index
            if frame_index < len(frames):
                explosion.shape(frames[frame_index])
                frame_index += 1
                window.update()
                time.sleep(1/FPS)
                window.ontimer(animate, 100)
                
        animate()
        
        destroy_manager(size, turtle_x, turtle_y, False, "Stab")
        
        # Show the blast
        def exploded():
            explosion.pendown()
            explosion.color("dark grey")
            explosion.pensize(15)
            explosion.forward(0.1)
            window.update()
            time.sleep(1/FPS)

        # Show the blast after animation finishes
        window.ontimer(exploded, 1300)
        
    ## -- Airstrikes --
    elif strike_type == "Airstrikes":
        
        # Calls plane maker function
        plane_wrapper = plane_maker(turtle_x)

        # The plane object
        plane = plane_wrapper[0]

        # The y coordinate
        start_y = plane_wrapper[1]

        # Spots of the air attacks
        air_attack_spots = []

        # Creates the locations where the bombs are dropped (every 100 units)
        for _ in range(13):
            start_y += 100
            air_attack_spots.append(start_y)

        # Calls bomb animation func
        air_bomb_anim(turtle_x, air_attack_spots, plane)

    # Confirms the animations are finished
    wait_for_finish = False

    # Chance of news popping up
    if random.randint(1, 8) == 8:
        news_manager()

        
## -- Name function --
def name_picker():

    # Note: I deleted easter egg 1
    
    """
    () -> None
    Creates a random city name and country
    """
    
    prefix_list = ["Greater ", "New ", "Old ", "West ", "East ", "North ", "South ", "Port ", "Inner ", "Outer "]
    names_list = ["Aghosta", "Arwesni", "Bogo", "Bellita", "Coch",
             "Dorstokina", "Daschler", "Engo", "Ervilla",
             "Far", "Freedom", "Fyrygistan", "Gogo", "Goancha",
             "Hell", "Heponia", "Illion", "Jay", "Koveoch", "Kalana", "Keupfer",
             "Lala", "Leonardo", "Loichnik", "Mandela", "Moust", "Night", "Opo",
             "Peurto", "Queens", "Resuchter", "Rooster", "Roackne", "Stupid",
             "Seaper", "Stone", "Tuvila", "Trayla", "Una", "Von", "Weschner",
             "Yawn", "Yellow", "Zoo", "Grestin"]
    city_list = [" Town", " City", "ville", "lands", "topia"]
    country_list = ["Empro Federation", "United Nations of Goastrovia", "Socialist Republic of Trechnonesia", "Jinxi", "Frencany", "Ceatua Union",
               "Werkish Kingdoms", "Andones", "Costi Vinch", "Kelon Republic", "Raostonston", "Obwinokii", "Temperi Empire"]

    # Responsible for choosing whether to have a prefix, suffix, or none
    town_or_prefix = random.randint(0, 5)

    name = names_list[random.randint(0, 44)]
    country = country_list[random.randint(0, 12)]

    # Prefix
    if town_or_prefix == 0:
        prefix = prefix_list[random.randint(0, 9)]
        city = ""

    # Suffix
    elif town_or_prefix == 1:
        city = city_list[random.randint(0, 4)]
        prefix = ""

    # Otherwise don't do anything
    else:
        city = ""
        prefix = ""

    # Easter egg 2
    if random.randint(0, 100) == 1:
        country = "The Great Divine Democratic People's United Socialist Federation of the Kingdom Nations of Hi(stan)"

    # Easter egg 3
    if prefix == "East " and name == "Grestin":
        country = "Arstotzka"

    # Easter egg 4
    if prefix == "West " and name == "Grestin":
        country = "Kolechia"

    # Easter egg 5
    if name == "Far" and city == "lands":
        country = "Minecraft"

    # Easrer egg 6
    if name == "Stupid" and city == " Town":
        country = "Bikini Bottom"

    # Combines all the elements into the details
    full = prefix + name + city + ", " + country

    # Changes the text
    topLabel["text"] = full


def loading_wrapper():
    """
    () -> int, int, str, int
    Responsible for processing information, making sure there are no errors, and a loading screen for the nuke type
    """

    # Is it still loading?
    global is_loading

    # Is the animation finished?
    global wait_for_finish

    # Get the strike type
    strike_type = type_box.get()

    def loading():
        # Get the size
        size = int(size_entry.get())

        # Progressbar line from https://www.youtube.com/watch?v=Grbx15jRjQA

        # Create window
        launch_window = tk.Toplevel(root)
        launch_window.title("Launching Program")
        launch_window.minsize(600, 125)

        def update():
            """
            () --> None
            Update the progress bar and calls the stop func if it equals 100
            """
            global prog_value

            # Update progress bar
            progress_bar['value'] = prog_value
        
            if prog_value >= 100:

                # Not manually stopping
                stop(False)
                

        def stop(manual_stop):
            """
            (Boolean) --> int, int, str, int

            Stops the progress bar program
            """
            global is_loading
            global prog_value
            nonlocal x
            nonlocal y
            nonlocal strike_type
            nonlocal size

            # Stop progress bar
            progress_bar.stop()

            # If not manually stopping, don't launch the attack
            if manual_stop == False:
                launch(x, y, strike_type, size)

            # Reset progress bar value
            prog_value = 0

            # Establishes that its no longer loading
            is_loading = False

            # Destroy window
            launch_window.destroy()

        def step():
            """
            () --> None

            Moves the progress bar value up
            """
            global prog_value

            # Increases progress value
            prog_value += 5

            # Calls update
            update() 

        # Frame
        prog_frame = ttk.Frame(launch_window, height=100, relief=tk.SUNKEN)
        prog_frame.pack(fill=tk.BOTH, padx=10, pady=10)

        # Label
        prog_label = ttk.Label(prog_frame, text="Launching...", font=TITLE)
        prog_label.pack(pady=10)

        # Progress bar
        progress_bar = ttk.Progressbar(prog_frame, mode='determinate')
        progress_bar.pack(expand=True, fill=tk.BOTH, pady=5)

        # Stop button
        stop_button = ttk.Button(prog_frame, text="Stop", command=lambda: stop(True))
        stop_button.pack(pady=10)

        def step_updater():
            """
            () --> None
            As long as it doesn't surpass a 100% and is still loading, increase prog value
            """
            
            global prog_value
            
            if (prog_value < 100 and is_loading == True):
                window.ontimer(step_updater, round(2.5*size))
                step()

        # Calls the loop func
        step_updater()

    try:
        # Tries getting x and y coordinates
        x = float(xcoords_entry.get())
        y = float(ycoords_entry.get())
        
    except ValueError:
        # If error, give error message
        messagebox.showwarning(title="Invalid Input.", message="Please input coordinates.")
    else:
        # Checks to see if its a stab charge and if its not animating
        if strike_type == "Stab" and wait_for_finish == False:

            # Launch without wait
            launch(x, y, strike_type, None)

        # Checks to see if its airstrikes and if its not animating
        elif strike_type == "Airstrikes" and wait_for_finish == False:

            # Launch without wait
            launch(x, y, strike_type, 100)

        # Checks to see if its animating
        elif wait_for_finish == True:

            # If it is, give error message
            messagebox.showwarning(title="Task overload.", message="Please wait for the launch to finish.")

        # If its a nuke, do this:
        else:
            try:
                # Try to get size value
                size = int(size_entry.get())
                
            except ValueError:
                # If cant, give error messgae
                messagebox.showwarning(title="Invalid Input.", message="Please input size.")
                
            else:
                # Size too small
                if size < 100 and strike_type == "Nuke":
                    messagebox.showwarning(title="Invalid Input.", message="Size is too small. Minimum is 100.")

                # Size too big
                elif size > 250 and strike_type == "Nuke":
                    messagebox.showwarning(title="Invalid Input.", message="Size is too big. Max is 250.")

                # Neither strike types
                elif strike_type != "Nuke" and strike_type != "Stab" and strike_type != "Airstrikes":

                    # Error message
                    messagebox.showwarning(title="Invalid Input.", message="Please select a type")

                # Tells program it is now loading and begins loading process
                elif is_loading == False:
                    is_loading = True
                    loading()

                # If it's still animating, give error message
                else:
                    messagebox.showwarning(title="Invalid Input.",
                                           message="Please wait until it finishes loading before launching again.")
## -- COntrol Panel UI --

# Title
title_frame = tk.Frame(root)
title = tk.Label(title_frame, text="Control Panel", font=TITLE)
title.pack()
title_frame.pack(pady=20)

# Coordinates
coords_frame = tk.Frame(root)
xcoords_label = ttk.Label(coords_frame, text="X coordinates", font=TEXT)
xcoords_label.grid(row=0, column=0)

xcoords_entry = ttk.Entry(coords_frame, width=7)
xcoords_entry.grid(row=0, column=1, padx=5)

ycoords_label = ttk.Label(coords_frame, text="Y coordinates", font=TEXT)
ycoords_label.grid(row=1, column=0, padx=5, pady=5)

ycoords_entry = ttk.Entry(coords_frame, width=7)
ycoords_entry.grid(row=1, column=1, padx=5, pady=5)

coords_frame.place(x=20, y=70)

# Location and type
types = ["Type", "Nuke", "Stab", "Airstrikes"]

loc_type_frame = tk.Frame(root)
loc_button = ttk.Button(loc_type_frame, text="Target", command=location_click)
loc_button.grid(row=0, column=0)

type_chose = tk.StringVar()
type_chose.trace_add("write", on_type_change)
type_box = ttk.Combobox(loc_type_frame, textvariable=type_chose, values=types, state="readonly", width=4)
type_box.current(0)
type_box.grid(row=0, column=1, padx=10)

# Size
size_frame = tk.Frame(root)
size_entry = ttk.Entry(loc_type_frame, width=8)
size_entry.grid(row=1, column=1, padx=15, pady=5)
init_placeholder(size_entry, "Size")

# Place location and type frame
loc_type_frame.place(x=206, y=70)

# Coordinates on click
on_off_frame = tk.Frame(root)
on_off_label = ttk.Label(on_off_frame, text="Target: Off", font=SMALL_TEXT)
on_off_label.grid(row=0, column=0)
on_off_frame.place(x=211, y=111)

# Launch button
launch_frame = tk.Frame(root)
launch_button = ttk.Button(launch_frame, text="LAUNCH", command=loading_wrapper)
launch_button.grid(row=0, column=0)
launch_frame.pack(pady=90)

## -- Map UI --

# Title
topLabel = tk.Label(map_window, text="", font=("Arial", 15))
topLabel.pack(pady=20)

# Canvas
canvas.pack()

# Population
pop_frame = ttk.Frame(map_window)
pop_label = ttk.Label(pop_frame, text=f"Population: {pop}", font=TEXT)
pop_label.pack()
pop_frame.pack(pady=10)


## -- Info UI --

# Window
info_window = tk.Toplevel(root)
info_window.title("Info")
info_window.minsize(1000, 200)


# Text
info1_frame = tk.Frame(info_window)
info1_label = tk.Label(info1_frame, text="Hello Player! There are a few things I would like to introduce to you before you play!", font=TITLE)
info1_label.pack()
info1_frame.pack(pady=10)

info2_frame = tk.Frame(info_window)
info2_label = tk.Label(info2_frame, text="The target button is a button that lets you choose your desired coordinates by clicking on the map. You must press button first, text below will tell you if its on or not", font=TEXT)
info2_label.pack()
info2_frame.pack(pady=10)

info3_frame = tk.Frame(info_window)
info3_label = tk.Label(info3_frame, text="Whatever you do, please don't close the programs (except control panel and this one). Errors will occur. Instead, if available, press the stop button.", font=TEXT)
info3_label.pack()
info3_frame.pack(pady=10)
info4_frame = tk.Frame(info_window)
info4_label = tk.Label(info4_frame, text="Last but not least, enjoy! I put a couple easter eggs and fun things like news papers and weird country names", font=TEXT)
info4_label.pack()
info4_frame.pack(pady=10)

# Call name picker function
name_picker()

# Update
window.update()
time.sleep(1/FPS)

# Root loop
root.mainloop()

