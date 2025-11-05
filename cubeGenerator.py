import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math

class RubiksCube:
    def __init__(self):
        self.dimensions = [1, 1, 1]  # x, y, z dimensions
        self.colors = [
            (1, 0, 0),    # Red
            (0, 1, 0),    # Green
            (0, 0, 1),    # Blue
            (1, 1, 0),    # Yellow
            (1, 0.5, 0),  # Orange
            (1, 1, 1)     # White
        ]
        self.rotation_x = 30
        self.rotation_y = 45
        self.mouse_down = False
        self.last_mouse_pos = None
        
    def draw_cube_face(self, vertices, color):
        glBegin(GL_QUADS)
        glColor3fv(color)
        for vertex in vertices:
            glVertex3fv(vertex)
        glEnd()
        
        # Draw black edges
        glLineWidth(2)
        glColor3f(0, 0, 0)
        glBegin(GL_LINE_LOOP)
        for vertex in vertices:
            glVertex3fv(vertex)
        glEnd()
    
    def draw_single_cube(self, x, y, z, size=0.9):
        half = size / 2
        cx, cy, cz = x, y, z
        
        # Define vertices for each face
        faces = [
            # Front face (z+)
            ([(cx-half, cy-half, cz+half), (cx+half, cy-half, cz+half),
              (cx+half, cy+half, cz+half), (cx-half, cy+half, cz+half)], self.colors[0]),
            # Back face (z-)
            ([(cx+half, cy-half, cz-half), (cx-half, cy-half, cz-half),
              (cx-half, cy+half, cz-half), (cx+half, cy+half, cz-half)], self.colors[1]),
            # Top face (y+)
            ([(cx-half, cy+half, cz-half), (cx-half, cy+half, cz+half),
              (cx+half, cy+half, cz+half), (cx+half, cy+half, cz-half)], self.colors[2]),
            # Bottom face (y-)
            ([(cx-half, cy-half, cz+half), (cx-half, cy-half, cz-half),
              (cx+half, cy-half, cz-half), (cx+half, cy-half, cz+half)], self.colors[3]),
            # Right face (x+)
            ([(cx+half, cy-half, cz-half), (cx+half, cy-half, cz+half),
              (cx+half, cy+half, cz+half), (cx+half, cy+half, cz-half)], self.colors[4]),
            # Left face (x-)
            ([(cx-half, cy-half, cz+half), (cx-half, cy-half, cz-half),
              (cx-half, cy+half, cz-half), (cx-half, cy+half, cz+half)], self.colors[5])
        ]
        
        for vertices, color in faces:
            self.draw_cube_face(vertices, color)
    
    def draw(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        
        # Position camera
        max_dim = max(self.dimensions)
        gluLookAt(0, 0, max_dim * 3 + 5, 0, 0, 0, 0, 1, 0)
        
        # Apply rotations
        glRotatef(self.rotation_x, 1, 0, 0)
        glRotatef(self.rotation_y, 0, 1, 0)
        
        # Center the cube
        offset_x = (self.dimensions[0] - 1) / 2
        offset_y = (self.dimensions[1] - 1) / 2
        offset_z = (self.dimensions[2] - 1) / 2
        
        # Draw all cubes
        for x in range(self.dimensions[0]):
            for y in range(self.dimensions[1]):
                for z in range(self.dimensions[2]):
                    self.draw_single_cube(x - offset_x, y - offset_y, z - offset_z)
    
    def grow_dimension(self, dim_index):
        if self.dimensions[dim_index] < 10:  # Max size limit
            self.dimensions[dim_index] += 1
    
    def shrink_dimension(self, dim_index):
        if self.dimensions[dim_index] > 1:
            self.dimensions[dim_index] -= 1
    
    def handle_mouse_motion(self, pos):
        if self.mouse_down and self.last_mouse_pos:
            dx = pos[0] - self.last_mouse_pos[0]
            dy = pos[1] - self.last_mouse_pos[1]
            self.rotation_y += dx * 0.5
            self.rotation_x += dy * 0.5
        self.last_mouse_pos = pos

def main():
    pygame.init()
    display = (800, 600)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("3D Rubik's Cube - Use 1,2,3 keys to grow, +/- to add/remove faces")
    
    glEnable(GL_DEPTH_TEST)
    glMatrixMode(GL_PROJECTION)
    gluPerspective(45, (display[0] / display[1]), 0.1, 50.0)
    glMatrixMode(GL_MODELVIEW)
    
    cube = RubiksCube()
    clock = pygame.time.Clock()
    
    print("Controls:")
    print("1 - Grow X dimension")
    print("2 - Grow Y dimension")
    print("3 - Grow Z dimension")
    print("+ - Add a face (increase all dimensions)")
    print("- - Remove a face (decrease all dimensions)")
    print("Mouse - Click and drag to rotate")
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == KEYDOWN:
                if event.key == K_1:
                    cube.grow_dimension(0)
                elif event.key == K_2:
                    cube.grow_dimension(1)
                elif event.key == K_3:
                    cube.grow_dimension(2)
                elif event.key == K_PLUS or event.key == K_EQUALS:
                    for i in range(3):
                        cube.grow_dimension(i)
                elif event.key == K_MINUS:
                    for i in range(3):
                        cube.shrink_dimension(i)
                elif event.key == K_ESCAPE:
                    running = False
            elif event.type == MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    cube.mouse_down = True
                    cube.last_mouse_pos = event.pos
            elif event.type == MOUSEBUTTONUP:
                if event.button == 1:
                    cube.mouse_down = False
            elif event.type == MOUSEMOTION:
                cube.handle_mouse_motion(event.pos)
        
        cube.draw()
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()

if __name__ == "__main__":
    main()