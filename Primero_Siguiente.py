def leer_gramatica():
    print("Ingresa la gramática (una producción por línea, vacío para terminar):")
    print("Formato: A -> B c | d | EPS\n")

    gramatica = {}
    no_terminales = set()

    while True:
        linea = input()
        if linea.strip() == "":
            break

        izq, der = linea.split("->")
        izq = izq.strip()
        producciones = [p.strip().split() for p in der.split("|")]

        gramatica[izq] = producciones
        no_terminales.add(izq)

    return gramatica, no_terminales


def validar_recursion_izquierda(gramatica):
    for nt, prods in gramatica.items():
        for prod in prods:
            if len(prod) > 0 and prod[0] == nt:
                print(f"❌ Recursión por la izquierda detectada en: {nt} -> {' '.join(prod)}")
                return False
    return True


def validar_no_definidos(gramatica, no_terminales):
    usados = set()

    for prods in gramatica.values():
        for prod in prods:
            for simbolo in prod:
                if simbolo.isupper() and simbolo != "EPS":
                    usados.add(simbolo)

    no_def = usados - no_terminales

    if no_def:
        print(f"❌ Símbolos no definidos: {no_def}")
        return False

    return True


def calcular_primero(gramatica):
    primero = {nt: set() for nt in gramatica}

    cambio = True
    while cambio:
        cambio = False

        for nt, prods in gramatica.items():
            for prod in prods:

                i = 0
                while True:
                    simbolo = prod[i]

                    if simbolo == "EPS":
                        if "EPS" not in primero[nt]:
                            primero[nt].add("EPS")
                            cambio = True
                        break

                    elif not simbolo.isupper():  # terminal
                        if simbolo not in primero[nt]:
                            primero[nt].add(simbolo)
                            cambio = True
                        break

                    else:  # no terminal
                        antes = len(primero[nt])

                        primero[nt].update(primero[simbolo] - {"EPS"})

                        if len(primero[nt]) != antes:
                            cambio = True

                        if "EPS" in primero[simbolo]:
                            i += 1
                            if i >= len(prod):
                                if "EPS" not in primero[nt]:
                                    primero[nt].add("EPS")
                                    cambio = True
                                break
                        else:
                            break

    return primero


def calcular_siguiente(gramatica, primero):
    siguiente = {nt: set() for nt in gramatica}
    inicio = list(gramatica.keys())[0]
    siguiente[inicio].add("$")

    cambio = True
    while cambio:
        cambio = False

        for nt, prods in gramatica.items():
            for prod in prods:
                for i, simbolo in enumerate(prod):

                    # 🔧 IGNORAR EPS AQUÍ
                    if simbolo == "EPS":
                        continue

                    if simbolo.isupper():

                        resto = prod[i+1:]

                        if resto:
                            first_resto = set()

                            for s in resto:
                                if s == "EPS":
                                    first_resto.add("EPS")
                                    break

                                elif s.isupper():
                                    first_resto.update(primero[s] - {"EPS"})
                                    if "EPS" not in primero[s]:
                                        break
                                else:
                                    first_resto.add(s)
                                    break
                            else:
                                first_resto.add("EPS")

                            antes = len(siguiente[simbolo])

                            siguiente[simbolo].update(first_resto - {"EPS"})

                            if "EPS" in first_resto:
                                siguiente[simbolo].update(siguiente[nt])

                            if len(siguiente[simbolo]) != antes:
                                cambio = True

                        else:
                            antes = len(siguiente[simbolo])
                            siguiente[simbolo].update(siguiente[nt])
                            if len(siguiente[simbolo]) != antes:
                                cambio = True

    return siguiente


def mostrar_resultados(primero, siguiente):
    print("\n📊 RESULTADOS:")
    print(f"{'No Terminal':<15}{'PRIMERO':<25}{'SIGUIENTE'}")

    for nt in primero:
        print(f"{nt:<15}{str(primero[nt]):<25}{siguiente[nt]}")


def main():
    while True:
        gramatica, nts = leer_gramatica()

        if not validar_recursion_izquierda(gramatica):
            continue

        if not validar_no_definidos(gramatica, nts):
            continue

        primero = calcular_primero(gramatica)
        siguiente = calcular_siguiente(gramatica, primero)

        mostrar_resultados(primero, siguiente)

        otra = input("\n¿Otra gramática? (s/n): ")
        if otra.lower() != 's':
            break


if __name__ == "__main__":
    main()