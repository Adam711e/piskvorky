# Piškvorky
# Adam Brentner, I. ročník, 34. st. skupina
# Zimní semestr 2025/2026
# Programování 1, NPRG030

import math
import time

VELIKOST = 10
VYHRA = 5
HLOUBKA = 3 # aby to bylo přijatelně rychlé
DEFENZIVITA = 1.2 # lze nastavit libovolně, dle toho jak moc chceme aby se bránil (vyšší číslo, větší defenzivita), mně pro hraní vyhovuje kostanta 1.2

HRAC = "X"
POCITAC = "O"

def vykresli_plochu():
    """
    Vytiskne aktuální stav hrací plochy do konzole včetně indexů řádků a sloupců.
    """
    print("\n   " + " ".join(f"{i:1}" for i in range(VELIKOST)))
    for i, radek in enumerate(hraci_plocha):
        print(f"{i:2} " + " ".join(radek))
    print("-" * 25)

def plocha_plna() -> bool:
    """
    Kontroluje, zda je hrací plocha plná, vrací True pokud ano, jinak False.
    """
    return all(hraci_plocha[i][j] != " " for i in range(VELIKOST) for j in range(VELIKOST))

def vyhra_z_policka(x: int, y: int, znak: str) -> bool:
    """
    Kontroluje, zda poslední zahraný tah na pozici [x, y] vytvořil výherní řadu.
    Prohledává okolí ve všech možných směrech (horizontálně, vertikálně, diagonálně).

    :param x: Řádek posledního tahu.
    :param y: Sloupec posledního tahu.
    :param znak: Znak aktuálního hráče.
    :return: True, pokud hráč vyhrál, jinak False.
    """
    smery = [(1, 0), (0, 1), (1, 1), (1, -1)]
    for dx, dy in smery:
        pocet = 1
        for smer in (1, -1):
            nx, ny = x + dx * smer, y + dy * smer
            while 0 <= nx < VELIKOST and 0 <= ny < VELIKOST and hraci_plocha[nx][ny] == znak:
                pocet += 1
                nx += dx * smer
                ny += dy * smer
        if pocet >= VYHRA:
            return True
    return False

def ohodnot_linii(delka: int, otevrene_konce: int) -> int:
    """
    Heuristická funkce pro ohodnocení jedné řady znaků.
    """
    if delka >= VYHRA: 
        return 100000

    if delka == VYHRA - 1:
        if otevrene_konce == 2: return 10000
        if otevrene_konce == 1: return 1000
        
    if delka == VYHRA - 2:
        if otevrene_konce == 2: return 1000
        if otevrene_konce == 1: return 100
        
    if delka == VYHRA - 3:
        if otevrene_konce == 2: return 100
        if otevrene_konce == 1: return 10
        
    return 0

def celkove_skore_desky() -> int:
    """
    Vyhodnotí celkový stav desky z pohledu strategie.
    Každá linie je hodnocena právě jednou – pouze pokud
    dané políčko je jejím začátkem.
    """
    skore = 0
    smery = [(1, 0), (0, 1), (1, 1), (1, -1)]

    for r in range(VELIKOST):
        for s in range(VELIKOST):
            znak = hraci_plocha[r][s]
            if znak == " ":
                continue

            for dx, dy in smery:
                pr = r - dx
                ps = s - dy
                if 0 <= pr < VELIKOST and 0 <= ps < VELIKOST and hraci_plocha[pr][ps] == znak: # není začátek linie
                    continue

                # délka linie
                delka = 0
                nx, ny = r, s
                while 0 <= nx < VELIKOST and 0 <= ny < VELIKOST and hraci_plocha[nx][ny] == znak:
                    delka += 1
                    nx += dx
                    ny += dy

                # volno vpřed
                volno_vpred = 0
                tx, ty = nx, ny
                while 0 <= tx < VELIKOST and 0 <= ty < VELIKOST and hraci_plocha[tx][ty] == " ":
                    volno_vpred += 1
                    tx += dx
                    ty += dy

                # volno vzad
                volno_vzad = 0
                bx, by = r - dx, s - dy
                while 0 <= bx < VELIKOST and 0 <= by < VELIKOST and hraci_plocha[bx][by] == " ":
                    volno_vzad += 1
                    bx -= dx
                    by -= dy

                if delka + volno_vpred + volno_vzad >= VYHRA:
                    otevrene = (volno_vpred > 0) + (volno_vzad > 0)
                    body = ohodnot_linii(delka, otevrene)
                    skore += body if znak == POCITAC else - DEFENZIVITA * body

    return skore

def generuj_tahy() -> list[tuple[int, int]]:
    """
    Generuje seznam volných polí, které jsou ve vzdálenost maximálně 2 od již obsazených.
    
    :return: Seznam souřadnic (řádek, sloupec) pro tyto volná pole.
    """
    tahy = set()
    
    for i in range(VELIKOST):
        for j in range(VELIKOST):
            if hraci_plocha[i][j] != " ":
                for dx in range(-2, 3):
                    for dy in range(-2, 3):
                        ni, nj = i + dx, j + dy
                        if 0 <= ni < VELIKOST and 0 <= nj < VELIKOST and hraci_plocha[ni][nj] == " ":
                            tahy.add((ni, nj))
    
    return list(tahy)

def minimax(hloubka: int, alfa: float, beta: float, maximalizuj: bool) -> float:
    """
    Implementace algoritmu Minimax s Alfa-Beta prořezáváním.
    Simuluje možné tahy a hledá nejlepší cestu k vítězství.
    """
    if plocha_plna(): #remíza, nikdo nevyhraje
        return 0
    
    if hloubka == 0:
        return celkove_skore_desky()
    
    tahy = generuj_tahy()
    
    if maximalizuj:
        max_eval = -math.inf
        for r, s in tahy:
            hraci_plocha[r][s] = POCITAC
            if vyhra_z_policka(r, s, POCITAC):
                hraci_plocha[r][s] = " "
                return 10000000 + hloubka # čím dříve dojde k výhře tím lépe
            else:
                eval = minimax(hloubka - 1, alfa, beta, False)
            hraci_plocha[r][s] = " "
            max_eval = max(max_eval, eval)
            alfa = max(alfa, max_eval)
            if beta <= alfa: break
        return max_eval
    else:
        min_eval = math.inf
        for r, s in tahy:
            hraci_plocha[r][s] = HRAC
            if vyhra_z_policka(r, s, HRAC):
                hraci_plocha[r][s] = " "
                return -10000000 - hloubka
            else:
                eval = minimax(hloubka - 1, alfa, beta, True)
            hraci_plocha[r][s] = " "
            min_eval = min(min_eval, eval)
            beta = min(beta, min_eval)
            if beta <= alfa: break
        return min_eval

def tah_pocitace() -> tuple[int, int]:
    """
    Najde nejlepší tah pro počítač.
    """
    tahy = generuj_tahy()

    nejlepsi_skore = -math.inf
    nejlepsi_tah = tahy[0]
    
    for r, s in tahy:
        hraci_plocha[r][s] = POCITAC
        if vyhra_z_policka(r, s, POCITAC):
            hraci_plocha[r][s] = " "
            return (r, s)
        skore = minimax(HLOUBKA - 1, -math.inf, math.inf, False)
        hraci_plocha[r][s] = " "
        if skore > nejlepsi_skore:
            nejlepsi_skore = skore
            nejlepsi_tah = (r, s)
    return nejlepsi_tah

if __name__ == "__main__":
    print("Piškvorky")
    hraci_plocha = [[" " for _ in range(VELIKOST)] for _ in range(VELIKOST)]
    vykresli_plochu()

    while True:
        # tah hráče
        try:
            vstup = input('Zadej tah ve formě "řádek sloupec": ').split()
            x, y = int(vstup[0]), int(vstup[1])
            if hraci_plocha[x][y] != " ":
                print("Políčko je obsazené!")
                continue
        except (ValueError, IndexError):
            print('Zadej dvě platná čísla oddělená mezerou (příklady - "0 1", "2 2", ..)')
            continue

        hraci_plocha[x][y] = HRAC
        vykresli_plochu()

        if vyhra_z_policka(x, y, HRAC):
            print("Gratuluji, vyhrál/a jsi!")
            break

        if plocha_plna():
            print("Remíza!")
            break

        # tah počítače
        start_time = time.time()
        rx, ry = tah_pocitace()
        hraci_plocha[rx][ry] = POCITAC
        
        vykresli_plochu()
        print(f"Počítač táhl na [{rx}, {ry}] (čas: {time.time() - start_time:.2f}s)")
        
        if vyhra_z_policka(rx, ry, POCITAC):
            print("Počítač vyhrál!")
            break

        if plocha_plna():
            print("Remíza!")
            break