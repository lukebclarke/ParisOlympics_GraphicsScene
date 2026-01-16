from BaseModel import BaseModel,DrawModelFromMesh
from mesh import *
from OpenGL.GL.framebufferobjects import *
from cubeMap import CubeMap
from shaders import *
from framebuffer import Framebuffer

class EnvironmentShader(BaseShaderProgram):
    def __init__(self, name='environment', map=None):
        """Initialises the shader for environment mapping"
        :param name: Shader name
        :param map: A cube map for the environment texture
        """
        BaseShaderProgram.__init__(self, name=name)
        self.add_uniform('sampler_cube')
        self.add_uniform('VM')
        self.add_uniform('VMiT')
        self.add_uniform('VT')

        self.map = map

    def bind(self, model, M):
        """
        Sets up the shader and binds necessary data
        :param model: 
        """
        #Activates shader program
        glUseProgram(self.program)
        
        if self.map is not None: #If we have cube map
            unit = len(model.mesh.textures)
            glActiveTexture(GL_TEXTURE0) 
            self.map.bind()
            self.uniforms['sampler_cube'].bind(0)
            #Binds the cube map texture

        P = model.scene.P  # get projection matrix from the scene
        V = model.scene.camera.V  # get view matrix from the camera

        # set the PVM matrix uniform
        self.uniforms['PVM'].bind(np.matmul(P, np.matmul(V, M)))

        # set the PVM matrix uniform
        self.uniforms['VM'].bind(np.matmul(V, M))

        # set the PVM matrix uniform
        self.uniforms['VMiT'].bind(np.linalg.inv(np.matmul(V, M))[:3, :3].transpose())

        self.uniforms['VT'].bind(V.transpose()[:3, :3])


class EnvironmentMappingTexture(CubeMap):
    def __init__(self, width=200, height=200):
        """
        Creates a cube map for environment mapping
        :param width: Width of cube map textures
        :param height: Height of cube map textures
        """
        CubeMap.__init__(self)

        self.done = False 

        self.width = width
        self.height = height

        #We have a framebuffer for each face of the cube map
        self.fbos = {
            GL_TEXTURE_CUBE_MAP_NEGATIVE_X: Framebuffer(),
            GL_TEXTURE_CUBE_MAP_POSITIVE_X: Framebuffer(),
            GL_TEXTURE_CUBE_MAP_NEGATIVE_Y: Framebuffer(),
            GL_TEXTURE_CUBE_MAP_POSITIVE_Y: Framebuffer(),
            GL_TEXTURE_CUBE_MAP_NEGATIVE_Z: Framebuffer(),
            GL_TEXTURE_CUBE_MAP_POSITIVE_Z: Framebuffer()
        }

        t = 0.0
        #Defines the view of each camera at each side of the cubemap
        self.views = {
            GL_TEXTURE_CUBE_MAP_NEGATIVE_X: np.matmul(translationMatrix([0, 0, t]), rotationMatrixY(-np.pi/2.0)),
            GL_TEXTURE_CUBE_MAP_POSITIVE_X: np.matmul(translationMatrix([0, 0, t]), rotationMatrixY(+np.pi/2.0)),
            GL_TEXTURE_CUBE_MAP_NEGATIVE_Y: np.matmul(translationMatrix([0, 0, t]), rotationMatrixX(+np.pi/2.0)),
            GL_TEXTURE_CUBE_MAP_POSITIVE_Y: np.matmul(translationMatrix([0, 0, t]), rotationMatrixX(-np.pi/2.0)),
            GL_TEXTURE_CUBE_MAP_NEGATIVE_Z: np.matmul(translationMatrix([0, 0, t]), rotationMatrixY(-np.pi)),
            GL_TEXTURE_CUBE_MAP_POSITIVE_Z: translationMatrix([0, 0, t]),
        }

        self.bind()
        for (face, fbo) in self.fbos.items():
            glTexImage2D(face, 0, self.format, width, height, 0, self.format, self.type, None) #Initialises each face of the cube map texture
            fbo.prepare(self, face) #Prepares each framebuffer object for rendering their cubemap face
        self.unbind() #Unbinds the cubemap texture after initialising it

    def update(self, scene):
        if self.done: #Only runs if the cube map hasn't already been rendered
            return

        self.bind()

        Pscene = scene.P

        scene.P = frustumMatrix(-1.0, +1.0, -1.0, +1.0, 1.0, 20.0)

        #Matches cubemap dimensions
        glViewport(0, 0, self.width, self.height)

        for (face, fbo) in self.fbos.items(): #For each cubemap face:
            fbo.bind() #Binds framebuffer
            scene.camera.V = self.views[face] #Updates camera view matrix

            scene.draw_reflections() #Renders the reflections

            scene.camera.update()
            fbo.unbind()

        #Reset the viewport
        glViewport(0, 0, scene.window_size[0], scene.window_size[1])

        scene.P = Pscene

        self.unbind()
