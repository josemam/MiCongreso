# -*- coding: utf-8 -*-

usage = '''
    Uso: python laopinioncoruna2json.py comunidad/provincia
    Devuelve blancos, nulos y votos los datos por salida estándar
    Advierte si el escrutinio no es del 100%
'''

# Obtiene los datos para data.json de:
# https://elecciones.laopinioncoruna.es/resultados-elecciones/generales
# Advierte si el escrutinio no es del 100%, de forma que se puede ir usando
# mientras progresa el escrutinio

def cas9(string, before, after):
    return string.split(before, 1)[1].split(after, 1)[0]

def get(ca_provincia, nombres_partidos):
    import requests as rq

    print('Consultando ' + ca_provincia + ' en elecciones.laopinioncoruna.es...')
    resp = rq.get('https://elecciones.laopinioncoruna.es/resultados-elecciones/generales/' + ca_provincia + '/', allow_redirects=False, stream=True)
    resp.raise_for_status() # lanza errores HTTP 4xx o 5xx, pero no 3xx
    if 300 <= resp.status_code < 400:
        raise rq.HTTPError('Redirección inesperada al leer ' + ca_provincia)
    if resp.text == '':
        raise IOError('HTML vacío recibido al leer ' + ca_provincia)
    resp.encoding = 'utf-8'

    fila_escrutado = cas9(resp.text, '<th class="ft-mol-table__th">', '</td>')
    if '100%' not in fila_escrutado:
        raise ValueError('No está el 100% escrutado: ' + cas9(cas9(fila_escrutado, '<td', '%'), '<strong>', '%') + '</strong>')

    '''import xml.etree.ElementTree as ET
    html = ET.fromstring('<main' + resp.text.split('<main')[1].split('</main>')[0] + '</main>')
    fila_escrutado = html.find('.ft-mol-table__th', ns)
    print(fila_escrutado)'''


if __name__ == '__main__':
    from sys import argv
    import json

    if len(argv) != 2:
        print(usage)

    ruta_carpeta = argv[1]
    with open(ruta_carpeta + '\\party.json') as f:
        partidos_json = json.load(f)["parties"]

    nombres_partidos = {partido["id"]: partido["name"] for partido in partidos_json}
    provincias = ["A Coruña", "Albacete", "Alicante", "Almería", "Araba", "Asturias", "Ávila", "Badajoz", "Baleares", "Barcelona", "Bizkaia", "Burgos", "Cáceres", "Cádiz", "Cantabria", "Castellón", "Ceuta", "Ciudad Real", "Córdoba", "Cuenca", "Gipuzkoa", "Girona", "Granada", "Guadalajara", "Huelva", "Huesca", "Jaén", "La Rioja", "Las Palmas", "León", "Lleida", "Lugo", "Madrid", "Málaga", "Melilla", "Murcia", "Navarra", "Ourense", "Palencia", "Pontevedra", "Salamanca", "SC de Tenerife", "Segovia", "Sevilla", "Soria", "Tarragona", "Teruel", "Toledo", "Valencia", "Valladolid", "Zamora", "Zaragoza"]
    blancos = {}
    nulos = {}
    resultados = {}
    for provincia in provincias:
        with open(ruta_carpeta + '\\' + provincia + '.json') as f:
            provincia_json = json.load(f)
        if provincia_json["pct_scrut"] != 100:
            print('Atención: el escrutinio de ' + provincia + ' está al ' + str(provincia_json["pct_scrut"]) + '% (última actualización: ' + provincia_json["update_time"] + ')')
        blancos[provincia] = provincia_json["blanks"]
        nulos[provincia] = provincia_json["nulls"]
        resultados[provincia] = {nombres_partidos[partido["id"]]: partido["votes"] for partido in provincia_json["parties"]}

    print('"blancos": {')
    print(',\n'.join('"' + provincia + '": ' + str(blancos[provincia]) for provincia in provincias))
    print('},\n')
    print('"nulos": {')
    print(',\n'.join('"' + provincia + '": ' + str(nulos[provincia]) for provincia in provincias))
    print('},\n')

    print('"resultados": {\n\n')
    print('\n},\n\n'.join('"' + provincia + '": {\n' + (',\n'.join('"' + partido + '": ' + str(resultados[provincia][partido]) for partido in resultados[provincia])) for provincia in provincias))
    print('}\n\n}\n},')

    '''
    import requests as rq
    resp = rq.get('https://estaticos-data.prensaiberica.es/statics/data/content/json/elections/gen/2026-11-29/congreso/party.json', allow_redirects=False, stream=True)
    resp.raise_for_status() # lanza errores HTTP 4xx o 5xx, pero no 3xx
    if 300 <= resp.status_code < 400:
        raise rq.HTTPError('Redirección inesperada al leer los nombres de los partidos')
    if resp.text == '':
        raise IOError('HTML vacío recibido al leer los nombres de los partidos')
    resp.encoding = 'utf-8'
    import json
    partidos_json = json.loads(resp.text).parties
    nombres_partidos = {partido.id: partido.name for partido in nombres_partidos_json}
    print(nombres_partidos["0001"])

    

    for ca_provincia in argv[1:]:
        get(ca_provincia, nombres_partidos)
    '''


'''
#import locale
import locale
from functools import cmp_to_key

locale.setlocale(locale.LC_COLLATE, '') # para ordenar correctamente en castellano # TODO: no funciona ni spanish-modern ni es ni '' (https://stackoverflow.com/a/1395480 sugiere que debe ser '')

def sort_by_key(kv):
    return cmp_to_key(locale.strcoll)(kv[0])


def get_only_file_in_zip_as_bytes(zipfilepath):
    import zipfile

    if zipfilepath[0:7] == 'http://' or zipfilepath[0:8] == 'https://':
        import requests
        import io
        print('Descargando archivo...')
        req = requests.get(zipfilepath, stream=True)
        if not req.ok:
            raise IOError('Error al descargar el archivo: ' + str(req))
        archive = zipfile.ZipFile(io.BytesIO(req.content), 'r')
    else:
        archive = zipfile.ZipFile(zipfilepath, 'r')

    filelist = archive.infolist()
    if len(filelist) > 1:
        raise ValueError('Hay más de un archivo en ' + zipfilepath)
    elif len(filelist) == 0:
        raise ValueError('No hay archivos en ' + zipfilepath)

    onlyfile = filelist[0]
    print('Encontrado el archivo ' + str(onlyfile.filename))
    return archive.read(onlyfile)

def ask_the_user_whether_to_continue(message):
    retry = ''
    while retry.lower() != 'y' and retry.lower() != 's' and retry.lower() != 'n':
        retry = input(message + ' s/n: ')
    if retry.lower() == 'n':
        exit(1)

nombres_estandarizados = {
    'Principado de Asturias': 'Asturias',
    'Illes Balears': 'Baleares',
    'Balears, Illes': 'Baleares',
    'Santa Cruz de Tenerife': 'SC de Tenerife',
    'Palmas, Las': 'Las Palmas',
    'Rioja, La': 'La Rioja',
    'Castilla - La Mancha': 'Castilla-La Mancha',
    'Comunidad de Madrid': 'Madrid',
    'Ciudad de Ceuta': 'Ceuta',
    'Ciudad de Melilla': 'Melilla',
    'Comunitat Valenciana': 'Comunidad Valenciana',
    'Alicante / Alacant': 'Alicante',
    'Castellón / Castelló': 'Castellón',
    'Valencia / València': 'Valencia',
    'Alicante/Alacant': 'Alicante',
    'Alacant/Alicante': 'Alicante',
    'Castellón/Castelló': 'Castellón',
    'Castelló/Castellón': 'Castellón',
    'Valencia/València': 'Valencia',
    'València/Valencia': 'Valencia',
    'Comunidad Foral de Navarra': 'Navarra',
    'Araba / Álava': 'Araba',
    'Araba/Álava': 'Araba',
    'Araba - Álava': 'Araba',
    'Coruña, A': 'A Coruña'
}

def nombre(string):
    if string in nombres_estandarizados:
        return nombres_estandarizados[string]
    return string

def process_data(data):
    partidos_full, partidos_short = data[1:3]
    primer_partido_col = [i for i, v in enumerate(partidos_full) if v is not None][0]

    for arr in (partidos_full, partidos_short):
        if any(a is None for a in arr[primer_partido_col::2]) or any(a is not None for a in arr[primer_partido_col+1::2]):
            raise ValueError('Las filas que indican los partidos no tienen el formato esperado')

    partidos_full  = [partido.strip().replace('"', '') for partido in  partidos_full[primer_partido_col::2]]
    partidos_short = [partido.strip().replace('"', '') for partido in partidos_short[primer_partido_col::2]]
    
    info_row = data[3]
    
    expected_columns = [(2, 'Nombre de Provincia'), (3, 'Población'), (-2, 'Votos en blanco'), (-1, 'Votos nulos')]
    
    for index, expected_name in expected_columns:
        if info_row[:primer_partido_col][index].lower() != expected_name.lower():
            ask_the_user_whether_to_continue('La columna donde se esperaba encontrar ' + expected_name + ' se llama ' + info_row[:primer_partido_col][index] + '. ¿Continuar?')

    ask_the_user_whether_to_continue('La lista de partidos es la siguiente: ' + str(partidos_full[0:4]) + '...' + str(partidos_full[-2:]) + ', en corto ' + str(partidos_short[0:6]) + '...' + str(partidos_short[-2:]) + '. ¿Es esto correcto?')

    circunscripciones = {}
    ultimo_censo = {}
    blancos = {}
    nulos = {}
    resultados = {}
    
    for row in data[4:]:
        if row[0] is not None and row[0].strip() != '': # probablemente fila con totales
            comunidad = nombre(row[0].strip())
            circunscripcion = nombre(row[2].strip())
            circunscripciones[comunidad] = sorted(([] if comunidad not in circunscripciones else circunscripciones[comunidad]) + [circunscripcion], key=cmp_to_key(locale.strcoll))

            ultimo_censo[circunscripcion] = row[3]
            blancos[circunscripcion] = row[primer_partido_col-2]
            nulos[circunscripcion] = row[primer_partido_col-1]
            
            row_resultados = row[primer_partido_col::2]
            
            resultados_circunscripcion = {}
            
            for (i, partido) in enumerate(partidos_short):
                votes = row_resultados[i]
                if votes is None:
                    errormsg = 'Encontrado un None en mitad de la tabla de datos. Circunscripción de ' + circunscripcion + ', partido ' + partido
                    votes = input(errormsg + '\nIntroduce el resultado a mano, o nada para devolver error y salir: ')
                    if votes.isdigit(): # determina si es un entero no negativo
                        votes = int(votes)
                    else:
                        raise ValueError(errormsg)
                if votes != 0:
                    resultados_circunscripcion[partido] = votes
            
            resultados[circunscripcion] = dict(sorted(resultados_circunscripcion.items(), key=lambda r: -r[1]))

    ultimo_censo = dict(sorted(ultimo_censo.items(), key=sort_by_key))
    blancos = dict(sorted(blancos.items(), key=sort_by_key))
    nulos = dict(sorted(nulos.items(), key=sort_by_key))
    resultados = dict(sorted(resultados.items(), key=sort_by_key))

    jsonitem = {#'CCAA': sorted([comunidad for comunidad in circunscripciones]),
                #'circunscripciones': circunscripciones,#{comunidad: circunscripciones[comunidad] for comunidad in sorted(circunscripciones)}, # TODO: orden
                'ultimo_censo': ultimo_censo,
                'blancos': blancos,
                'nulos': nulos,
                'resultados': resultados
               }
    # TODO: falta ordenar los resultados de cada circunscripción por votos de cada candidatura
    # TODO: luego están los colores, que habrá que meterlos a mano. Está el tema de que al abrir index en local no se ve ná, quizá se pueda probar con apache y htdocs. Modificar la fuente de datos en el README

    outputfile = 'temp.json'
    with open(outputfile, 'w', encoding='utf-8') as fjson:
        import json
        outputstring = json.dumps(jsonitem, ensure_ascii=False, indent=0).replace('},\n', '},\n\n').replace('"resultados": {\n', '"resultados": {\n\n\n').replace('\n}\n}\n}', '\n}\n\n}\n}')
        fjson.write(outputstring)
    
    print('Datos volcados a ' + outputfile + '. Faltan CCAA, circunscripciones y colores, al inicio, que se pueden copiar de otros.')

if __name__ == '__main__':
    from sys import argv
    import openpyxl
    import io

    if len(argv) == 1:
        print(usage)

    for arg in argv[1:]:
        filebytes = get_only_file_in_zip_as_bytes(arg)
        filepseudopath = io.BytesIO(filebytes)
        xlsx = openpyxl.load_workbook(filepseudopath, read_only=True) # el modo read_only impide que lance un error porque openpyxl no sabe manejar la imagen que hay

        sheets = xlsx.sheetnames
        if len(sheets) > 1:
            raise ValueError('Hay más de una hoja ' + zipfileurl)
        elif len(sheets) == 0:
            raise ValueError('No hay hojas en ' + zipfileurl)

        onlysheetname = sheets[0]
        print('Encontrada la hoja ' + onlysheetname)
        onlysheet = xlsx[onlysheetname]
        onlysheet.reset_dimensions()

        max_column = max(max((i for i, v in enumerate(row) if v.value is not None), default=0) for row in onlysheet)
        data = [row for row in onlysheet.iter_rows(max_col=max_column, values_only=True) if not all(a is None for a in row)]
        xlsx.close()
        process_data(data)
'''