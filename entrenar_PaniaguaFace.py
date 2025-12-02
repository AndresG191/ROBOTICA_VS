import cv2
import numpy as np
import os

##REQUIERE : pip install opencv-contrib-python -> PARA UTILIZAR CV2.FACE

def train(images, labels):
	#buscar cv2 face
	face_recognizer = cv2.face.EigenFaceRecognizer_create()

	print("Inicia Entrenamiento...")
	face_recognizer.train(images, np.array(labels))
	print("Entrenamiento Finalizado")
	dir = "modelo/"
	if not os.path.exists(dir):
		os.makedirs(dir)
		print(f"Carpeta creada: {dir}")

	ruta_completa_modelo = os.path.join(dir, 'modeloEigenFace.xml')

	face_recognizer.write(ruta_completa_modelo)

	face_recognizer.write( dir + 'modeloEigenFace.xml')
	print("Modelo almacenado!!!")