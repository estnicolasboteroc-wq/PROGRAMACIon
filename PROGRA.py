import tkinter as tk
import random
import time
import threading

class Carrera:
    def __init__(self, root):
        self.root = root
        self.root.title("🏁 Simulador de Carrera con Imágenes")

        self.canvas = tk.Canvas(root, width=900, height=450, bg="white")
        self.canvas.pack()

        

        full_img = tk.PhotoImage(file="carro.png")
            
        self.img_carro = full_img.subsample(5, 5) 

        self.meta_derecha = 850
        self.meta_izquierda = 10
        self.vehiculos = []
        self.direccion = []
        self.vueltas = []
        self.tiempos = {}
        self.carrera_activa = False

        
        frame = tk.Frame(root)
        frame.pack(pady=10)
        tk.Label(frame, text="Apuesta (1-10):").grid(row=0, column=0)
        self.apuesta = tk.Entry(frame, width=5)
        self.apuesta.grid(row=0, column=1)
        tk.Label(frame, text="Rondas:").grid(row=0, column=2)
        self.rondas_entry = tk.Entry(frame, width=5)
        self.rondas_entry.insert(0, "1")
        self.rondas_entry.grid(row=0, column=3)
        tk.Label(frame, text="Velocidad:").grid(row=0, column=4)
        self.slider = tk.Scale(frame, from_=1, to=10, orient="horizontal")
        self.slider.set(5)
        self.slider.grid(row=0, column=5)
        tk.Button(frame, text="Iniciar Carrera", command=self.iniciar).grid(row=0, column=6)

        
        for i in range(10):
            y = 30 + i * 40
            if self.img_carro:
                
                v = self.canvas.create_image(10, y, anchor="nw", image=self.img_carro)
            else:
                v = self.canvas.create_rectangle(10, y, 60, y+25, fill="blue")
            
            self.vehiculos.append(v)
            self.direccion.append(1)
            self.vueltas.append(0)

    def iniciar(self):
        
        self.tiempos = {}
        try:
            self.rondas = int(self.rondas_entry.get())
            self.apuesta_usuario = int(self.apuesta.get())
        except:
            self.rondas = 1
            self.apuesta_usuario = 1
            
        self.carrera_activa = True

        for i, v in enumerate(self.vehiculos):
            y = 30 + i * 40
            self.canvas.coords(v, 10, y)
            self.direccion[i] = 1
            self.vueltas[i] = 0

        self.inicio_tiempo = time.time()
        for i in range(10):
            threading.Thread(target=self.mover_vehiculo, args=(i,), daemon=True).start()

        self.verificar_fin()

    def mover_vehiculo(self, i):
        while self.carrera_activa and i not in self.tiempos:
            velocidad = random.randint(2, 6) * (self.slider.get() / 5)

            def mover():
                v = self.vehiculos[i]
                self.canvas.move(v, velocidad if self.direccion[i] == 1 else -velocidad, 0)
                
                coords = self.canvas.coords(v)
                x = coords[0]

                if x >= self.meta_derecha - 50:
                    self.direccion[i] = -1
                if x <= self.meta_izquierda:
                    if self.direccion[i] == -1: 
                        self.vueltas[i] += 1
                    self.direccion[i] = 1

                if self.vueltas[i] >= self.rondas:
                    self.tiempos[i] = time.time() - self.inicio_tiempo

            self.root.after(0, mover)
            time.sleep(0.04)

    def verificar_fin(self):
        if len(self.tiempos) < 10:
            self.root.after(100, self.verificar_fin)
        else:
            self.carrera_activa = False
            self.resultados()

    def resultados(self):
        ranking = sorted(self.tiempos.items(), key=lambda x: x[1])
        ventana = tk.Toplevel(self.root)
        ventana.title("🏆 Resultados")
        
        ganador = ranking[0][0] + 1
        txt = "🎉 ¡Ganaste!" if ganador == self.apuesta_usuario else f"❌ Ganó el {ganador}"
        tk.Label(ventana, text=txt, font=("Arial", 12, "bold")).pack(pady=10)
        
        for pos, (vehiculo, tiempo) in enumerate(ranking, start=1):
            tk.Label(ventana, text=f"{pos}. Vehículo {vehiculo+1} - {tiempo:.2f}s").pack()

root = tk.Tk()
app = Carrera(root)
root.mainloop()