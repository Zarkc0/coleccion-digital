import os
import struct

CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_TXT = os.path.join(CARPETA, "coleccion.txt")
ARCHIVO_BIN = os.path.join(CARPETA, "estadisticas.bin")

FORMATO = "<iiif"
TAMANO_REGISTRO = struct.calcsize(FORMATO)

CAMPOS = ["id", "titulo", "autor", "anio", "tema"]


def pedir_texto(mensaje):
    while True:
        try:
            texto = input(mensaje).strip()
            if not texto:
                raise ValueError("La entrada no puede estar vacia.")
            if "|" in texto:
                raise ValueError("No se permite el caracter '|'.")
            return texto
        except ValueError as error:
            print(f"  Error: {error}")


def pedir_numero(mensaje, minimo, maximo, tipo=int):
    while True:
        texto = pedir_texto(mensaje)
        try:
            numero = tipo(texto)
            if not minimo <= numero <= maximo:
                raise ValueError("fuera de rango")
            return numero
        except ValueError:
            print(f"  Error: escribe un numero valido entre {minimo} y {maximo}.")


def crear_archivos():
    for ruta, modo in ((ARCHIVO_TXT, "a"), (ARCHIVO_BIN, "ab")):
        archivo = None
        try:
            archivo = open(ruta, modo)
        except OSError as error:
            print(f"No se pudo crear {ruta}: {error}")
        finally:
            if archivo:
                archivo.close()


def guardar_texto(libro):
    with open(ARCHIVO_TXT, "a", encoding="utf-8") as archivo:
        archivo.write("|".join(str(libro[campo]) for campo in CAMPOS) + "\n")


def leer_texto():
    libros = []
    try:
        with open(ARCHIVO_TXT, "r", encoding="utf-8") as archivo:
            for numero_linea, linea in enumerate(archivo, start=1):
                try:
                    datos = linea.strip().split("|")
                    if len(datos) != len(CAMPOS):
                        raise ValueError("numero de campos incorrecto")
                    libro = dict(zip(CAMPOS, datos))
                    libro["id"] = int(libro["id"])
                    libros.append(libro)
                except ValueError as error:
                    print(f"Linea {numero_linea} danada, se omite ({error}).")
    except FileNotFoundError:
        print("El archivo de texto no existe todavia.")
    return libros


def guardar_binario(id_libro, angustia, popularidad, calificacion):
    with open(ARCHIVO_BIN, "ab") as archivo:
        archivo.write(struct.pack(FORMATO, id_libro, angustia, popularidad, calificacion))


def leer_binario():
    estadisticas = {}
    archivo = None
    try:
        archivo = open(ARCHIVO_BIN, "rb")
        while True:
            bloque = archivo.read(TAMANO_REGISTRO)
            if not bloque:
                break
            if len(bloque) != TAMANO_REGISTRO:
                raise ValueError("el archivo binario tiene un registro incompleto")
            id_libro, angustia, popularidad, calificacion = struct.unpack(FORMATO, bloque)
            estadisticas[id_libro] = {
                "angustia": angustia,
                "popularidad": popularidad,
                "calificacion": calificacion,
            }
    except FileNotFoundError:
        print("El archivo binario no existe todavia.")
    except (OSError, ValueError) as error:
        print(f"Error al leer el archivo binario: {error}")
    finally:
        if archivo:
            archivo.close()
    return estadisticas


def agregar_elemento():
    libros = leer_texto()
    titulo = pedir_texto("Titulo: ")
    if any(libro["titulo"].lower() == titulo.lower() for libro in libros):
        print("Ese libro ya esta registrado.")
        return

    libro = {
        "titulo": titulo,
        "autor": pedir_texto("Autor: "),
        "anio": pedir_numero("Anio de publicacion: ", 1, 2026),
        "tema": pedir_texto("Tema principal: "),
    }
    angustia = pedir_numero("Nivel de angustia (1-100): ", 1, 100)
    popularidad = pedir_numero("Popularidad (1-100): ", 1, 100)
    calificacion = pedir_numero("Calificacion (0-10): ", 0, 10, float)

    try:
        if os.path.exists(ARCHIVO_BIN) and os.path.getsize(ARCHIVO_BIN) % TAMANO_REGISTRO:
            raise ValueError("estadisticas.bin esta danado")
        ids = [l["id"] for l in libros] + list(leer_binario())
        libro["id"] = max(ids, default=0) + 1
        guardar_binario(libro["id"], angustia, popularidad, calificacion)
        guardar_texto(libro)
    except (OSError, ValueError) as error:
        print(f"No se pudo guardar el libro: {error}")
    else:
        print(f"Libro guardado con ID {libro['id']}.")
    finally:
        print("Operacion de guardado finalizada.")


def mostrar_libro(libro):
    print(f"[{libro['id']}] {libro['titulo']} - {libro['autor']} ({libro['anio']})")
    print(f"    Tema: {libro['tema']}")


def mostrar_estadisticas(datos):
    print(f"    Angustia: {datos['angustia']}/100 | "
          f"Popularidad: {datos['popularidad']}/100 | "
          f"Calificacion: {datos['calificacion']:.1f}")


def mostrar_coleccion():
    libros = leer_texto()
    if not libros:
        print("La coleccion esta vacia.")
        return
    for libro in libros:
        mostrar_libro(libro)
    print(f"Total de libros: {len(libros)}")


def buscar_elemento():
    nombre = pedir_texto("Nombre a buscar: ").lower()
    encontrados = [l for l in leer_texto() if nombre in l["titulo"].lower()]
    if not encontrados:
        print("No se encontro ningun libro con ese nombre.")
        return
    estadisticas = leer_binario()
    for libro in encontrados:
        mostrar_libro(libro)
        if libro["id"] in estadisticas:
            mostrar_estadisticas(estadisticas[libro["id"]])


def mostrar_datos_binarios():
    estadisticas = leer_binario()
    if not estadisticas:
        print("No hay datos binarios para mostrar.")
        return
    titulos = {l["id"]: l["titulo"] for l in leer_texto()}
    for id_libro, datos in estadisticas.items():
        print(f"[{id_libro}] {titulos.get(id_libro, '(sin datos de texto)')}")
        mostrar_estadisticas(datos)


def menu():
    crear_archivos()
    opciones = {
        "1": agregar_elemento,
        "2": mostrar_coleccion,
        "3": buscar_elemento,
        "4": mostrar_datos_binarios,
    }
    while True:
        print("\n===== MI COLECCION DIGITAL =====")
        print("  Literatura autodestructiva")
        print("1. Agregar elemento")
        print("2. Mostrar coleccion completa")
        print("3. Buscar elemento por nombre")
        print("4. Mostrar datos binarios")
        print("5. Salir")
        opcion = input("Elige una opcion: ").strip()

        if opcion == "5":
            print("Cerrando el catalogo. Hasta la proxima lectura!")
            break
        if opcion not in opciones:
            print("Opcion no valida, elige del 1 al 5.")
            continue
        try:
            opciones[opcion]()
        except OSError as error:
            print(f"Error al trabajar con los archivos: {error}")


if __name__ == "__main__":
    try:
        menu()
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma interrumpido por el usuario.")