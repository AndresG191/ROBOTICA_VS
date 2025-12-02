import cv2
import numpy as np
import os

def train(images, labels):
	face_recognizer = cv2.face.FisherFaceRecognizer_create()

	print("Inicia Entrenamiento...")
	face_recognizer.train(images, np.array(labels))
	print("Entrenamiento Finalizado")
	dir = "modelo/"
	if not os.path.exists(dir):
		os.makedirs(dir)
		print(f"Carpeta creada: {dir}")

	ruta_completa_modelo = os.path.join(dir, 'modeloFisherFace.xml')

	face_recognizer.write(ruta_completa_modelo)

	
	face_recognizer.write( dir + 'modeloFisherFace.xml')
	print("Modelo almacenado!!!")
