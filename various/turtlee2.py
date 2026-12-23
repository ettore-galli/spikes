import turtle



def get_screen_wh():
    screen = turtle.Screen()
    return screen.window_width(), screen.window_height()

def poly(t:turtle, n, length):
    for _ in range(n):
        t.backward(length)
        t.left(360/n)

def fly_to(t, x, y):
    t.penup()
    t.goto(x, y)
    t.pendown()

def draw(t:turtle):
    t.speed(9)

    for n in range(3, 50):
        length = 20
        w, h = get_screen_wh()
        h_start =  0.9 * (h/2)
        w_start = (length/2)
    
        fly_to(t, w_start, h_start)
    
        poly(t, n, length)
    turtle.done()



if __name__ == '__main__':
    tarta = turtle.Turtle()
    draw(t=tarta)