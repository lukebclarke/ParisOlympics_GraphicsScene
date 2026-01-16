from BaseModel import BaseModel
from matutils import poseMatrix
from OpenGL.GL import *
import numpy as np
from mesh import Mesh
from material import Material
from texture import Texture


class Ground(Mesh):
    def __init__(self, width=10, length=10, grid_size=10, material=Material(Ka=[0.5, 0.5, 0.5], Kd=[0.6, 0.6, 0.9], Ks=[1., 1., 0.9], Ns=15.0)):
        #Create a grid with a specified number of rows and columns
        rows = grid_size
        cols = grid_size

        #Generate vertices
        vertices = np.zeros((rows * cols, 3), dtype='f')
        vertex_colors = np.zeros((rows * cols, 3), dtype='f')
        texture_coords = np.zeros((rows * cols, 2), dtype='f')

        #Define step sizes
        x_step = width / (cols - 1)
        z_step = length / (rows - 1)

        #Generate the grid of vertices
        for i in range(rows):
            for j in range(cols):
                vertices[i * cols + j, 0] = j * x_step - width / 2  # X
                vertices[i * cols + j, 1] = 0.0  # Y (flat ground)
                vertices[i * cols + j, 2] = i * z_step - length / 2  # Z

                #Set vertex color based on position (optional)
                vertex_colors[i * cols + j, 0] = float(i) / float(rows)
                vertex_colors[i * cols + j, 1] = float(j) / float(cols)

                #Set texture coordinates
                texture_coords[i * cols + j, 0] = float(j) / float(cols - 1)
                texture_coords[i * cols + j, 1] = float(i) / float(rows - 1)

        #Generate indices for the grid faces (each square is split into two triangles)
        faces = []
        for i in range(rows - 1):
            for j in range(cols - 1):
                #First triangle (bottom-left, top-left, top-right)
                faces.append([i * cols + j, (i + 1) * cols + j, (i + 1) * cols + (j + 1)])

                #Second triangle (bottom-left, top-right, bottom-right)
                faces.append([i * cols + j, (i + 1) * cols + (j + 1), i * cols + (j + 1)])

        #Convert faces list to numpy array
        indices = np.array(faces, dtype=np.uint32)

        #Initialize the Mesh with the generated data
        Mesh.__init__(self,
                      vertices=vertices,
                      faces=indices,
                      textureCoords=texture_coords,
                      material=material
                      )
