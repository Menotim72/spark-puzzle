from math import sin, cos, tau
import pygame

BOARD_SIZE = 720
DISK_RADIUS = 320
SPARK_RADIUS = 60
SIDEBAR_WIDTH = 355
FONT_SIZE = 24
MAX_INLINE_DESCRIPTION_LENGTH = 14
MAX_DESCRIPTION_LENGTH = 25
IMAGES = 18 
MAX_SLOTS = 12


def circle_pos(fract):
    r = DISK_RADIUS * 0.9 - SPARK_RADIUS
    cx = r*sin(tau*fract) + BOARD_SIZE/2
    cy = -r*cos(tau*fract) + BOARD_SIZE/2
    return (cx, cy)


def spark_draw_pos(tpl):
    return (tpl[0] - SPARK_RADIUS, tpl[1] - SPARK_RADIUS)


def pos_in_slot(i, slots, pos):
    cx, cy = circle_pos(i/slots)
    return (pos[0] - cx)**2 + (pos[1] - cy)**2 <= SPARK_RADIUS**2


def held_overlaps_slot(i, slots, pos):
    cx, cy = circle_pos(i/slots)
    return (pos[0] - cx)**2 + (pos[1] - cy)**2 <= (2*SPARK_RADIUS)**2


def is_normal(spark, base_level):
    if not spark[1] or spark[0] == base_level:
        return True
    if len(spark[1]) > 2:
        return False
    return (is_normal(spark[1][0], base_level)
            and is_normal(spark[1][1], base_level))


def describe_spark(spark, base_level):
    if is_normal(spark, base_level):
        return str(spark[0])
    if all(is_normal(x, base_level) for x in spark[1]):
        superscript = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')
        return str(spark[0]) + str(len(spark[1])).translate(superscript)
    return (f'{spark[0]}['
            + f'{" ".join(describe_spark(x, base_level) for x in spark[1])}]')


class Board:
    def __init__(self):
        self.surface = pygame.Surface((BOARD_SIZE, BOARD_SIZE))
        self.spark_images = [
            pygame.image.load(f'images/spark{i}.png').convert_alpha()
            for i in range(IMAGES+1)
        ]
        self.slots = 4
        # slots needed to make a new spark
        self.slots_needed = 1
        # level at which sparks are made
        self.base_level = 1
        # sparks in each slot
        self.sparks = [(0, ())] * self.slots
        # spark being held by the mouse
        self.held = None
        self.held_is_merge = False
        # position the held sparks will go to when released
        self.heldslot = None
        self.holding_right = False

        self.draw()

    def add_slot(self):
        if self.slots < MAX_SLOTS:
            self.sparks.append((0, ()))
            self.slots += 1

    def del_slot(self):
        for i in range(self.slots):
            if not self.sparks[i][0]:
                self.slots -= 1
                del self.sparks[i]
                break

    def incr_base_level(self):
        if self.base_level < IMAGES:
            self.base_level += 1

    def decr_base_level(self):
        if self.base_level > 1:
            self.base_level -= 1

    def incr_slots_needed(self):
        if self.slots_needed < self.slots:
            self.slots_needed += 1

    def decr_slots_needed(self):
        if self.slots_needed > 1:
            self.slots_needed -= 1

    def selection(self):
        for i in range(self.slots):
            if pos_in_slot(i, self.slots, pygame.mouse.get_pos()):
                return i
        return None

    def draw(self):
        self.surface.fill('white')
        pygame.draw.circle(self.surface, 'black', (BOARD_SIZE/2, BOARD_SIZE/2),
                           DISK_RADIUS, 5)
        for i in range(self.slots):
            self.surface.blit(self.spark_images[self.sparks[i][0]],
                              spark_draw_pos(circle_pos(i/self.slots)))

        if self.held:
            mx, my = pygame.mouse.get_pos()
            heldx = max(SPARK_RADIUS, min(BOARD_SIZE - SPARK_RADIUS, mx))
            heldy = max(SPARK_RADIUS, min(BOARD_SIZE - SPARK_RADIUS, my))
            self.surface.blit(self.spark_images[self.held[0]],
                              spark_draw_pos((heldx, heldy)))

    def update(self):
        left, _, right = pygame.mouse.get_pressed()

        sel = self.selection()
        slots_left = len([x for x in self.sparks if x[0] == 0])
        if self.held and not left:
            # stopped holding left, release held sparks
            self.sparks[self.heldslot] = self.held
            self.held = None
            self.held_is_merge = False
        elif self.held and sel is not None:
            # passed over a spark while holding another, maybe merge them or
            # assign the held spark to go to that slot when we release it
            if self.held_is_merge:
                if self.sparks[sel][0] + 1 == self.held[0]:
                    self.held = (self.held[0],
                                 self.held[1] + (self.sparks[sel],))
                    self.sparks[sel] = (0, ())
                    self.heldslot = sel
            elif not self.sparks[sel][0]:
                self.heldslot = sel
            elif self.sparks[sel][0] == self.held[0] < IMAGES:
                self.held_is_merge = True
                self.held = (self.held[0] + 1,
                             (self.held, self.sparks[sel]))
                self.sparks[sel] = (0, ())
                self.heldslot = sel
        elif left and sel is not None:
            # left-clicked on a slot, make a new spark there or start holding
            # an existing one
            if self.sparks[sel][0]:
                self.held = self.sparks[sel]
                self.heldslot = sel
                self.sparks[sel] = (0, ())
            elif slots_left >= self.slots_needed:
                self.sparks[sel] = (self.base_level, ())
        elif right and not self.holding_right and sel is not None:
            # right-clicked on a slot, disassemble or delete the spark
            if not self.sparks[sel][1] or self.sparks[sel][0] == self.base_level:
                self.sparks[sel] = (0, ())
            elif len(self.sparks[sel][1]) <= slots_left + 1:
                comps = self.sparks[sel][1]
                self.sparks[sel] = (0, ())
                i = delta = 0
                while i < len(comps):
                    if not self.sparks[(sel+delta) % self.slots][0]:
                        self.sparks[(sel+delta) % self.slots] = comps[i]
                        i += 1
                    if (i < len(comps)
                        and not self.sparks[(sel-delta) % self.slots][0]):
                        self.sparks[(sel-delta) % self.slots] = comps[i]
                        i += 1
                    delta += 1
        self.holding_right = right


class Sidebar:
    def __init__(self):
        self.surface = pygame.Surface((SIDEBAR_WIDTH, BOARD_SIZE))
        self.holding_left = False
        self.font = pygame.font.Font('fonts/NimbusSans-Bold.otf', FONT_SIZE)
        self.hover_description = ''
        self.held_description = ''

        self.minus_slots = pygame.Rect(5, 5, FONT_SIZE, FONT_SIZE)
        self.plus_slots = pygame.Rect(SIDEBAR_WIDTH - 5 - FONT_SIZE,
                                      5, FONT_SIZE, FONT_SIZE)
        self.minus_base_level = pygame.Rect(5, 10 + FONT_SIZE, FONT_SIZE,
                                            FONT_SIZE)
        self.plus_base_level = pygame.Rect(SIDEBAR_WIDTH - 5 - FONT_SIZE,
                                           10 + FONT_SIZE, FONT_SIZE,
                                           FONT_SIZE)
        self.minus_slots_needed = pygame.Rect(5, 15 + 2*FONT_SIZE, FONT_SIZE,
                                            FONT_SIZE)
        self.plus_slots_needed = pygame.Rect(SIDEBAR_WIDTH - 5 - FONT_SIZE,
                                             15 + 2*FONT_SIZE, FONT_SIZE,
                                             FONT_SIZE)

    def collidepoint(self, rect, pos):
        return rect.collidepoint((pos[0] - BOARD_SIZE - 5, pos[1]))

    def write(self, text, pos):
        surf = self.font.render(text, True, 'black')
        self.surface.blit(surf, pos)

    def write_centered(self, text, posy):
        surf = self.font.render(text, True, 'black')
        _, _, text_width, _ = surf.get_rect()
        self.surface.blit(surf, (SIDEBAR_WIDTH/2 - text_width/2, posy))

    def draw_button(self, text, rect):
        pygame.draw.rect(self.surface, 'lightgrey', rect)
        pygame.draw.rect(self.surface, 'black', rect, 2)
        surf = self.font.render(text, True, 'black')
        _, _, text_width, text_height = surf.get_rect()
        posx = rect.x + rect.width/2 - text_width/2
        posy = rect.y + rect.height/2 - text_height/2
        self.surface.blit(surf, (posx, posy))

    def draw(self, board):
        self.surface.fill('white')

        dy = 5

        self.draw_button('-', self.minus_slots)
        self.write_centered(f"Slots ({board.slots})", dy)
        self.draw_button('+', self.plus_slots)
        dy += FONT_SIZE + 5

        self.draw_button('-', self.minus_base_level)
        self.write_centered(f"Base level ({board.base_level})", dy)
        self.draw_button('+', self.plus_base_level)
        dy += FONT_SIZE + 5

        self.draw_button('-', self.minus_slots_needed)
        self.write_centered(f"Slots needed ({board.slots_needed})", dy)
        self.draw_button('+', self.plus_slots_needed)
        dy += FONT_SIZE + 5
        
        if len(self.hover_description) <= MAX_INLINE_DESCRIPTION_LENGTH:
            self.write('Mouse over: ' + self.hover_description, (5, dy))
        elif len(self.hover_description) <= MAX_DESCRIPTION_LENGTH:
            self.write('Mouse over: ', (5, dy))
            dy += FONT_SIZE
            self.write(self.hover_description, (5, dy))
        else:
            hd = self.hover_description[:2] + '...' + self.hover_description[-1]
            self.write('Mouse over: ' + hd, (5, dy))
        dy += FONT_SIZE + 5

        if len(self.held_description) <= MAX_INLINE_DESCRIPTION_LENGTH:
            self.write('Holding: ' + self.held_description, (5, dy))
        elif len(self.held_description) <= MAX_DESCRIPTION_LENGTH:
            self.write('Holding: ', (5, dy))
            self.write(self.held_description, (5, dy + FONT_SIZE))
        else:
            hd = self.held_description[:2] + '...' + self.held_description[-1]
            self.write('Holding: ' + hd, (5, dy))

    def update(self, board):
        left, _, _ = pygame.mouse.get_pressed()
        clicked = left and not self.holding_left
        self.holding_left = left
        pos = pygame.mouse.get_pos()
        if pos[0] <= BOARD_SIZE + 5:
            sel = board.selection()
            if sel is not None and board.sparks[sel][0]:
                self.hover_description = describe_spark(board.sparks[sel],
                                                        board.base_level)
            else:
                self.hover_description = ''
            if board.held:
                self.held_description = describe_spark(board.held,
                                                       board.base_level)
            else:
                self.held_description = ''
        if not clicked:
            return

        if self.collidepoint(self.minus_slots, pos):
            board.del_slot()
        if self.collidepoint(self.plus_slots, pos):
            board.add_slot()
        if self.collidepoint(self.minus_base_level, pos):
            board.decr_base_level()
        if self.collidepoint(self.plus_base_level, pos):
            board.incr_base_level()
        if self.collidepoint(self.minus_slots_needed, pos):
            board.decr_slots_needed()
        if self.collidepoint(self.plus_slots_needed, pos):
            board.incr_slots_needed()


def main():
    pygame.init()
    screen = pygame.display.set_mode((BOARD_SIZE + SIDEBAR_WIDTH + 5,
                                      BOARD_SIZE))
    board = Board()
    sidebar = Sidebar()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        board.update()
        sidebar.update(board)

        board.draw()
        sidebar.draw(board)
        screen.blit(board.surface, (0, 0))
        screen.blit(sidebar.surface, (BOARD_SIZE + 5, 0))
        pygame.display.flip()


if __name__ == "__main__":
    main()
