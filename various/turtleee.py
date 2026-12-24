import turtle

t = turtle.Turtle()

def get_screen_wh():

    screen = turtle.Screen()

    return screen.window_width(), screen.window_height()

def poly(n, length):
    for _ in range(n):
        t.backward(length)
        t.left(360/n)

def fly_to(x, y):
    t.penup()
    t.goto(x, y)
    t.pendown()

t.speed(9)

for n in range(3, 50):
    length = 20
    w, h = get_screen_wh()
    h_start =  0.9 * (h/2)
    w_start = (length/2)
 
    fly_to(w_start, h_start)
   
    poly(n, length)
turtle.done()