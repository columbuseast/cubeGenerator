import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math

class RubiksCube:
    def __init__(self):
        self.dimensions = [1, 1, 1]  # x, y, z dimensions
        # Opposite color pairs: white/yellow, blue/green, red/orange
        self.colors = {
            'front': (1, 0, 0),      # Red (z+)
            'back': (1, 0.5, 0),     # Orange (z-)
            'top': (1, 1, 1),        # White (y+)
            'bottom': (1, 1, 0),     # Yellow (y-)
            'right': (0, 0, 1),      # Blue (x+)
            'left': (0, 1, 0)        # Green (x-)
        }
        self.rotation_x = 30
        self.rotation_y = 45
        self.mouse_down = False
        self.last_mouse_pos = None
        
        # Slice rotation state
        self.selected_slice = None  # (axis, index)
        self.selected_axis = 0  # 0=X, 1=Y, 2=Z
        self.selected_index = 0  # Which slice on that axis
        self.rotating_slice = False
        self.slice_rotation_angle = 0
        
        # Store permanent rotations for each cube
        self.cube_rotations = {}  # key: (x,y,z), value: rotation matrix or angles
        
    def is_on_surface(self, x, y, z):
        """Check if cube position is on the surface (not interior)"""
        on_x_edge = (x == 0 or x == self.dimensions[0] - 1)
        on_y_edge = (y == 0 or y == self.dimensions[1] - 1)
        on_z_edge = (z == 0 or z == self.dimensions[2] - 1)
        return on_x_edge or on_y_edge or on_z_edge
    
    def draw_cube_face(self, vertices, color, is_selected_edge=False):
        glBegin(GL_QUADS)
        glColor3fv(color)
        for vertex in vertices:
            glVertex3fv(vertex)
        glEnd()
        
        # Draw edges - thicker for selected slice
        if is_selected_edge:
            glLineWidth(5)
        else:
            glLineWidth(2)
        glColor3f(0, 0, 0)
        glBegin(GL_LINE_LOOP)
        for vertex in vertices:
            glVertex3fv(vertex)
        glEnd()
    
    def draw_single_cube(self, cx, cy, cz, x, y, z, size=0.9):
        """Draw a single cube with proper face colors based on grid position"""
        half = size / 2
        
        # Check if this cube is in the selected slice
        is_in_selected = (self.selected_slice and 
                         self.is_in_slice(x, y, z, self.selected_slice[0], self.selected_slice[1]))
        
        # Determine which faces to draw based on position in the grid
        faces = []
        
        # Front face (z+) - Red
        if z == self.dimensions[2] - 1:
            faces.append(([(cx-half, cy-half, cz+half), (cx+half, cy-half, cz+half),
                          (cx+half, cy+half, cz+half), (cx-half, cy+half, cz+half)], 
                         self.colors['front']))
        
        # Back face (z-) - Orange
        if z == 0:
            faces.append(([(cx+half, cy-half, cz-half), (cx-half, cy-half, cz-half),
                          (cx-half, cy+half, cz-half), (cx+half, cy+half, cz-half)], 
                         self.colors['back']))
        
        # Top face (y+) - White
        if y == self.dimensions[1] - 1:
            faces.append(([(cx-half, cy+half, cz-half), (cx-half, cy+half, cz+half),
                          (cx+half, cy+half, cz+half), (cx+half, cy+half, cz-half)], 
                         self.colors['top']))
        
        # Bottom face (y-) - Yellow
        if y == 0:
            faces.append(([(cx-half, cy-half, cz+half), (cx-half, cy-half, cz-half),
                          (cx+half, cy-half, cz-half), (cx+half, cy-half, cz+half)], 
                         self.colors['bottom']))
        
        # Right face (x+) - Blue
        if x == self.dimensions[0] - 1:
            faces.append(([(cx+half, cy-half, cz-half), (cx+half, cy-half, cz+half),
                          (cx+half, cy+half, cz+half), (cx+half, cy+half, cz-half)], 
                         self.colors['right']))
        
        # Left face (x-) - Green
        if x == 0:
            faces.append(([(cx-half, cy-half, cz+half), (cx-half, cy-half, cz-half),
                          (cx-half, cy+half, cz-half), (cx-half, cy+half, cz+half)], 
                         self.colors['left']))
        
        for vertices, color in faces:
            self.draw_cube_face(vertices, color, is_in_selected)
    
    def is_in_slice(self, x, y, z, axis, index):
        """Check if cube at (x,y,z) is in the slice"""
        if axis == 0:  # X axis
            return x == index
        elif axis == 1:  # Y axis
            return y == index
        else:  # Z axis
            return z == index
    
    def draw_cube_at(self, x, y, z, offset_x, offset_y, offset_z):
        """Draw a single cube, applying all rotations"""
        # Calculate the centered position
        cx = x - offset_x
        cy = y - offset_y
        cz = z - offset_z
        
        glPushMatrix()
        
        # Apply permanent rotations first
        key = (x, y, z)
        if key in self.cube_rotations:
            rot = self.cube_rotations[key]
            if rot['x'] != 0:
                glTranslatef(cx, 0, 0)
                glRotatef(rot['x'], 1, 0, 0)
                glTranslatef(-cx, 0, 0)
            if rot['y'] != 0:
                glTranslatef(0, cy, 0)
                glRotatef(rot['y'], 0, 1, 0)
                glTranslatef(0, -cy, 0)
            if rot['z'] != 0:
                glTranslatef(0, 0, cz)
                glRotatef(rot['z'], 0, 0, 1)
                glTranslatef(0, 0, -cz)
        
        # Apply current slice rotation if rotating
        if self.rotating_slice and self.selected_slice and self.is_in_slice(x, y, z, self.selected_slice[0], self.selected_slice[1]):
            if self.selected_slice[0] == 0:  # X axis
                glTranslatef(cx, 0, 0)
                glRotatef(self.slice_rotation_angle, 1, 0, 0)
                glTranslatef(-cx, 0, 0)
            elif self.selected_slice[0] == 1:  # Y axis
                glTranslatef(0, cy, 0)
                glRotatef(self.slice_rotation_angle, 0, 1, 0)
                glTranslatef(0, -cy, 0)
            else:  # Z axis
                glTranslatef(0, 0, cz)
                glRotatef(self.slice_rotation_angle, 0, 0, 1)
                glTranslatef(0, 0, -cz)
        
        self.draw_single_cube(cx, cy, cz, x, y, z)
        glPopMatrix()
    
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
        offset_x = (self.dimensions[0] - 1) / 2.0
        offset_y = (self.dimensions[1] - 1) / 2.0
        offset_z = (self.dimensions[2] - 1) / 2.0
        
        # Draw only surface cubes
        for x in range(self.dimensions[0]):
            for y in range(self.dimensions[1]):
                for z in range(self.dimensions[2]):
                    if self.is_on_surface(x, y, z):
                        self.draw_cube_at(x, y, z, offset_x, offset_y, offset_z)
    
    def grow_dimension(self, dim_index):
        if self.dimensions[dim_index] < 10:  # Max size limit
            self.dimensions[dim_index] += 1
    
    def shrink_dimension(self, dim_index):
        if self.dimensions[dim_index] > 1:
            self.dimensions[dim_index] -= 1
    
    def select_slice(self, axis, index):
        """Select a slice for rotation"""
        self.selected_slice = (axis, index)
        self.selected_axis = axis
        self.selected_index = index
        self.slice_rotation_angle = 0
        self.rotating_slice = False
        axis_names = ['X', 'Y', 'Z']
        print(f"Selected slice: {axis_names[axis]} axis, index {index}")
    
    def cycle_slice_axis(self):
        """Cycle through X, Y, Z axes"""
        self.selected_axis = (self.selected_axis + 1) % 3
        self.selected_index = 0
        self.selected_slice = (self.selected_axis, self.selected_index)
        axis_names = ['X', 'Y', 'Z']
        print(f"Cycled to {axis_names[self.selected_axis]} axis, slice {self.selected_index}")
    
    def cycle_slice_forward(self):
        """Cycle to next slice on current axis"""
        max_index = self.dimensions[self.selected_axis] - 1
        self.selected_index = (self.selected_index + 1) % (max_index + 1)
        self.selected_slice = (self.selected_axis, self.selected_index)
        axis_names = ['X', 'Y', 'Z']
        print(f"Selected {axis_names[self.selected_axis]} axis, slice {self.selected_index}")
    
    def cycle_slice_backward(self):
        """Cycle to previous slice on current axis"""
        max_index = self.dimensions[self.selected_axis] - 1
        self.selected_index = (self.selected_index - 1) % (max_index + 1)
        self.selected_slice = (self.selected_axis, self.selected_index)
        axis_names = ['X', 'Y', 'Z']
        print(f"Selected {axis_names[self.selected_axis]} axis, slice {self.selected_index}")
    
    def rotate_slice(self, delta):
        """Rotate the selected slice"""
        if self.selected_slice:
            self.slice_rotation_angle += delta
            # Snap to 90 degree increments when close
            if abs(self.slice_rotation_angle % 90) < 5:
                self.slice_rotation_angle = round(self.slice_rotation_angle / 90) * 90
    
    def finish_slice_rotation(self):
        """Complete the slice rotation and permanently apply it"""
        if self.selected_slice and self.rotating_slice:
            # Snap to nearest 90 degrees
            self.slice_rotation_angle = round(self.slice_rotation_angle / 90) * 90
            
            # Only apply if there was actually a rotation
            if abs(self.slice_rotation_angle) > 0:
                # Store the rotation for all cubes in this slice
                axis, index = self.selected_slice
                for x in range(self.dimensions[0]):
                    for y in range(self.dimensions[1]):
                        for z in range(self.dimensions[2]):
                            if self.is_on_surface(x, y, z) and self.is_in_slice(x, y, z, axis, index):
                                key = (x, y, z)
                                if key not in self.cube_rotations:
                                    self.cube_rotations[key] = {'x': 0, 'y': 0, 'z': 0}
                                
                                # Add the rotation
                                if axis == 0:  # X axis
                                    self.cube_rotations[key]['x'] += self.slice_rotation_angle
                                elif axis == 1:  # Y axis
                                    self.cube_rotations[key]['y'] += self.slice_rotation_angle
                                else:  # Z axis
                                    self.cube_rotations[key]['z'] += self.slice_rotation_angle
                
                print(f"Applied rotation of {self.slice_rotation_angle} degrees")
            
            self.rotating_slice = False
            self.slice_rotation_angle = 0
    
    def handle_mouse_motion(self, pos):
        if self.mouse_down and self.last_mouse_pos:
            dx = pos[0] - self.last_mouse_pos[0]
            dy = pos[1] - self.last_mouse_pos[1]
            
            if self.selected_slice:
                # Start rotating the slice
                self.rotating_slice = True
                self.rotate_slice(dx * 2)
            else:
                # Rotate the entire cube
                self.rotation_y += dx * 0.5
                self.rotation_x += dy * 0.5
        self.last_mouse_pos = pos

def main():
    pygame.init()
    display = (800, 600)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("3D Rubik's Cube - Use number keys to select slices")
    
    glEnable(GL_DEPTH_TEST)
    glMatrixMode(GL_PROJECTION)
    gluPerspective(45, (display[0] / display[1]), 0.1, 50.0)
    glMatrixMode(GL_MODELVIEW)
    
    cube = RubiksCube()
    clock = pygame.time.Clock()
    
    print("Controls:")
    print("1,2,3 - Grow X, Y, Z dimensions")
    print("+ - Add a face (increase all dimensions)")
    print("- - Remove a face (decrease all dimensions)")
    print("\nSlice Selection:")
    print("Q - Cycle through axes (X → Y → Z)")
    print("W - Next slice on current axis")
    print("E - Previous slice on current axis")
    print("SPACE - Deselect slice")
    print("Mouse - Click and drag to rotate cube or selected slice")
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == KEYDOWN:
                # Dimension controls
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
                
                # Slice selection controls
                elif event.key == K_q:
                    cube.cycle_slice_axis()
                elif event.key == K_w:
                    cube.cycle_slice_forward()
                elif event.key == K_e:
                    cube.cycle_slice_backward()
                
                elif event.key == K_SPACE:
                    cube.selected_slice = None
                    print("Deselected slice")
                elif event.key == K_ESCAPE:
                    running = False
                    
            elif event.type == MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    cube.mouse_down = True
                    cube.last_mouse_pos = event.pos
            elif event.type == MOUSEBUTTONUP:
                if event.button == 1:
                    cube.mouse_down = False
                    if cube.rotating_slice:
                        cube.finish_slice_rotation()
            elif event.type == MOUSEMOTION:
                cube.handle_mouse_motion(event.pos)
        
        cube.draw()
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()

if __name__ == "__main__":
    main()