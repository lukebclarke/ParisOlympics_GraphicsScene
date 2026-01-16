import pygame
import random

from cubeMap import FlattenCubeMap
from scene import Scene
from lightSource import LightSource
from blender import load_obj_file
from BaseModel import DrawModelFromMesh
from shaders import *
from sphereModel import Sphere
from skyBox import *
from environmentMapping import *
from groundModel import *
from matutils import *

class ParisScene(Scene):
    def __init__(self):
        """
        Initialises the Olympics Opening Ceremony scene, and sets up objects, lighting, environment mapping and a skybox
        :return: None
        """

        Scene.__init__(self)

        self.light = LightSource(self, position=[0,20,0], Ia=[0.1, 0.1, 0.1], Id=[0.5, 0.5, 0.5], Is=[0.2,0.2,0.2])

        self.shaders='environment'

        #Eiffel Tower
        meshes = load_obj_file('models/uvEiffel.obj')
        self.add_models_list(
            [DrawModelFromMesh(scene=self, M=np.matmul(translationMatrix([0,-1,-13]), scaleMatrix([0.2,0.2,0.2])), mesh=mesh, shader=PhongShader(), name='eiffel') for mesh in meshes]
        )

        #The Ground
        ground_mesh = Ground(width=50, length=50, grid_size=40, material=Material(texture="concrete.jpg"))
        self.ground_model = DrawModelFromMesh(scene=self, M=poseMatrix(position=[0, -1, 0], scale=[1,1,1]), mesh=ground_mesh, shader=PhongShader(), name="ground")

        #Olympic Rings
        rings_rotation = rotationMatrixY(3*(np.pi/2)) #Rotate 270 degrees (in radians)
        meshes = load_obj_file('models/logo.obj')
        self.add_models_list(
            #Need to chain transformations
            [DrawModelFromMesh(scene=self, M=np.matmul(translationMatrix([0,2,-7]), np.matmul(rings_rotation, scaleMatrix([0.5,0.5,0.5]))), mesh=mesh, shader=PhongShader(), name='logo') for mesh in meshes]
        )

        #Crowd
        self.crowd = []
        meshes = load_obj_file('models/justPeople.obj')

        rows = 3
        cols = 7
        spacing = 3

        for row in range(rows):
            for col in range(cols):
                #Used to find the position of each huddle
                xDiff = (col - cols // 2) * spacing
                zDiff = (row - rows // 2) * spacing
                pos = [xDiff, -1, zDiff]
            
                #We use a flat shader for the crowd to help with performance
                self.add_models_list(DrawModelFromMesh(scene=self, M=np.matmul(translationMatrix(pos), scaleMatrix([0.011,0.011,0.011])), mesh=mesh, shader=FlatShader(), name='people') for mesh in meshes)


        #Skybox
        self.skybox = SkyBox(scene=self)

        #Light source (sphere)
        self.show_light = DrawModelFromMesh(scene=self, M=poseMatrix(position=self.light.position, scale=0.2), mesh=Sphere(material=Material(Ka=[10,10,10])), shader=FlatShader())

        #Sets up environment mapping
        self.environment = EnvironmentMappingTexture(width=400, height=400)

        #For animations
        self.animationRunning = False

        self.bustlingFactor = 3 #How far the crowds move

        self.radius = 10 #For the light show
        self.speed = 0.001
        self.center = [0, 3, 0]

    def moveLightCircle(self):
        """
        Moves light in a circle whilst changing its colour
        :return: None
        """

        ticks = pygame.time.get_ticks()

        cycle_time = 20000 #Total time for full cycle
        t = (ticks % cycle_time) / cycle_time #Time between 0-1

        #Uses sine waves to smoothly transition between colours
        r = np.abs(0.35 * np.sin(2 * np.pi * t))
        g = np.abs(0.35 * np.sin(2 * np.pi * (t + 1/3))) #Offset to make it more smooth 
        b = np.abs(0.35 * np.sin(2 * np.pi * (t + 2/3)))
        colour = [r + 0.1,g + 0.1,b + 0.1]

        #Moves light in a circle
        angle = ticks * self.speed

        x = self.center[0] + self.radius * np.cos(angle)
        z = self.center[2] + self.radius * np.cos(angle)

        #Updates light to new position and colour
        self.light.update(position=[x, self.center[1], z], Ia=colour, Id=colour, Is=colour)

    def bustleCrowd(self, crowd):
        """
        Randomly moves the crowd a small amount in a random direction
        """
        transMat = translationMatrix([random.uniform(-self.bustlingFactor, self.bustlingFactor), 0, random.uniform(-self.bustlingFactor, self.bustlingFactor)])
        crowd.M = np.matmul(crowd.M, transMat)

    def draw_reflections(self):
        """
        Used to create reflections for the skybox and each model in the scene
        :return: None
        """
        self.skybox.draw()

        for model in self.models:
            model.draw()

    def update(self):
        """
        Updates the scene (when the lights are on, this is called every frame)
        :return: None
        """
        if self.animationRunning:
            self.moveLightCircle()

    def draw(self, framebuffer=False):
        """
        Draw all models in the scene
        :return: None
        """

        #First we need to clear the scene, we also clear the depth buffer to handle occlusions
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        #When using a framebuffer, we do not update the camera to allow for arbitrary viewpoint.
        if not framebuffer:
            self.camera.update()
        
        #Draw the skybox
        self.skybox.draw()

        #When rendering the framebuffer we ignore the reflective object 
        if not framebuffer:
            self.environment.update(self)

        #Loop over all models in the list and draw them
        for model in self.models:
            model.draw()
            if model.name == "people" and self.animationRunning:
                self.bustleCrowd(model)

        #Draw the ground
        self.ground_model.draw()

        #Draw the light
        self.show_light.draw()

        #Display scene using double buffering
        if not framebuffer:
            pygame.display.flip()

    def keyboard(self, event):
        """
        Process additional keyboard events (turning lights on)
        :return: None
        """
        Scene.keyboard(self, event)

        #Starts and stops animations
        if event.key == pygame.K_s: #When S is pressed, play
            self.animationRunning = True
        if event.key == pygame.K_f: #When F is pressed, stop
            self.animationRunning = False
                
if __name__ == '__main__':
    #Initialises the main scene
    scene = ParisScene()

    #Draws the scene
    scene.run()
                         
