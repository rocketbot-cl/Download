# coding: utf-8
"""
Base para desarrollo de modulos externos.
Para obtener el modulo/Funcion que se esta llamando:
     GetParams("module")

Para obtener las variables enviadas desde formulario/comando Rocketbot:
    var = GetParams(variable)
    Las "variable" se define en forms del archivo package.json

Para modificar la variable de Rocketbot:
    SetVar(Variable_Rocketbot, "dato")

Para obtener una variable de Rocketbot:
    var = GetVar(Variable_Rocketbot)

Para obtener la Opcion seleccionada:
    opcion = GetParams("option")


Para instalar librerias se debe ingresar por terminal a la carpeta "libs"
    
    pip install <package> -t .

"""
import requests
import os
"""
    Obtengo el modulo que fueron invocados
"""

DEFAULT_CONNECT_TIMEOUT = 30  # segundos para establecer la conexión
DEFAULT_READ_TIMEOUT = 60     # segundos para esperar la respuesta


def to_seconds(value, default):
    
    import math
    
    if value in (None, ""):
        return default
    
    try:
        value = float(value)
    except (ValueError):
        raise Exception("The timeout must be a number of seconds.")
    
    if not math.isfinite(value) or value <= 0:
        raise Exception("The timeout must be a positive number of seconds.")
    return value


def request(method, url, timeout, **kwargs):
    import requests
    try:
        return requests.request(method, url, timeout=timeout, **kwargs)
    except requests.exceptions.ConnectTimeout:
        raise Exception(f"Could not connect to download within {timeout[0]:g} seconds.")
    except requests.exceptions.ReadTimeout:
        raise Exception(f"Download did not respond within {timeout[1]:g} seconds.")
    except requests.exceptions.ConnectionError as e:
        raise Exception(f"Connection error with download: {e}")
    
    
module = GetParams("module")

if module == "Download":
    url = GetParams("url")
    file_folder = GetParams("file_folder")
    local_filename = GetParams("file_name")
    timeout = (DEFAULT_CONNECT_TIMEOUT, to_seconds(GetParams('timeout'), DEFAULT_READ_TIMEOUT))
    var_ = GetParams("result")    

    #local_filename = url.split('/')[-1]
    # NOTE the stream=True parameter below
    
    try:
        with request("get", url, timeout=timeout, stream=True, verify=False) as r:
            r.raise_for_status()
            if not local_filename:
                local_filename = r.headers['content-disposition'].split("=")[1]
            
            local_filename = os.path.join(os.sep, *file_folder.split(os.sep),*local_filename.split("/"))
            
            with open(local_filename, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192): 
                    if chunk: # filter out keep-alive new chunks
                        f.write(chunk)
                        # f.flush()
    except Exception as e:
        raise Exception(f"Error downloading file: {e}")


    try:
        SetVar( var_,  local_filename)
    except Exception as e:
        raise Exception(e)
