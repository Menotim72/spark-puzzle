from math import sin, cos, tau
import pygame

SCREEN_SIZE = 720
DISK_RADIUS = 320
SPARK_RADIUS = 60
BASE_LEVEL = 1
SLOTS_NEEDED = 1
IMAGES = 5


def circle_pos(fract):
    r = DISK_RADIUS * 0.9 - SPARK_RADIUS
    cx = r*sin(tau*fract) + SCREEN_SIZE/2
    cy = -r*cos(tau*fract) + SCREEN_SIZE/2
    return (cx, cy)


def spark_draw_pos(tpl):
    return (tpl[0] - SPARK_RADIUS, tpl[1] - SPARK_RADIUS)


def pos_in_slot(i, n, pos):
    cx, cy = circle_pos(i/n)
    return (pos[0] - cx)**2 + (pos[1] - cy)**2 <= SPARK_RADIUS**2


def held_overlaps_slot(i, n, pos):
    cx, cy = circle_pos(i/n)
    return (pos[0] - cx)**2 + (pos[1] - cy)**2 <= (2*SPARK_RADIUS)**2


def initialize(n):
    screen = pygame.display.set_mode((720, 720))
    screen.fill('white')
    pygame.draw.circle(screen, 'black', (360, 360), 320, 5)
    images = [pygame.image.load(f'images/spark{i}.png').convert_alpha()
              for i in range(IMAGES+1)]
    # image = pygame.transform.smoothscale(image, (80, 80))
    for i in range(n):
        screen.blit(images[0], spark_draw_pos(circle_pos(i/n)))
    pygame.display.flip()
    return screen, images


def draw_screen(screen, n, images, levels, heldlevel):
    screen.fill('white')
    pygame.draw.circle(screen, 'black', (360, 360), 320, 5)
    for i in range(n):
        screen.blit(images[levels[i]], spark_draw_pos(circle_pos(i/n)))
    if heldlevel:
        screen.blit(images[heldlevel], spark_draw_pos(pygame.mouse.get_pos()))
    pygame.display.flip()


def main():
    n = 4
    screen, images = initialize(n)
    sparks = [(0, ())] * n
    held = []
    heldpos = None
    holding_right = False
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        left, _, right = pygame.mouse.get_pressed()
        sel = None
        for i in range(n):
            if pos_in_slot(i, n, pygame.mouse.get_pos()):
                sel = i
                break

        slots_left = len([x for x in sparks if x[0] == 0])
        if held and not left:
            if len(held) > 1:
                sparks[heldpos] = (held[0][0] + 1, tuple(held))
            else:
                sparks[heldpos] = held[0]
            held = []
        elif held:
            mergesel = None
            for i in range(n):
                if held_overlaps_slot(i, n, pygame.mouse.get_pos()):
                    mergesel = i
                    break
            if mergesel is None:
                pass
            elif sparks[mergesel][0] == 0:
                heldpos = mergesel
            elif sparks[mergesel][0] == held[0][0] < IMAGES:
                held.append(sparks[mergesel])
                sparks[mergesel] = (0, ())
                heldpos = mergesel
        elif left and sel is not None:
            if sparks[sel][0]:
                held.append(sparks[sel])
                sparks[sel] = (0, ())
            elif slots_left >= SLOTS_NEEDED:
                sparks[sel] = (BASE_LEVEL, ())
        elif right and not holding_right and sel is not None:
            if not sparks[sel][1]:
                sparks[sel] = (0, ())
            elif len(sparks[sel][1]) <= slots_left + 1:
                comps = sparks[sel][1]
                sparks[sel] = (0, ())
                i = delta = 0
                while i < len(comps):
                    if not sparks[(sel+delta) % n][0]:
                        sparks[(sel+delta) % n] = comps[i]
                        i += 1
                    if i < len(comps) and not sparks[(sel-delta) % n][0]:
                        sparks[(sel-delta) % n] = comps[i]
                        i += 1
                    delta += 1
        holding_right = right
        
        if not held:
            heldlevel = 0
        elif len(held) == 1:
            heldlevel = held[0][0]
        else:
            heldlevel = held[0][0] + 1
        draw_screen(screen, n, images, [spark[0] for spark in sparks], heldlevel)


if __name__ == "__main__":
    main()
