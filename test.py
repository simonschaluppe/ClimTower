import pygame

pygame.init()
screen = pygame.display.set_mode((300, 300))
clock = pygame.time.Clock()

# Load image
img = pygame.image.load("assets/img/pv_eastwest.png")  # or path to your file
img = img.convert()  # Make sure it's 24-bit

# Set colorkey to magenta
colorkey = (255, 0, 255)
img.set_colorkey(colorkey)
print("Colorkey applied:", img.get_colorkey())

# Main loop
running = True
while running:
    screen.fill((30, 30, 30))
    screen.blit(img, (100, 100))

    pygame.draw.rect(
        screen, (255, 0, 0), img.get_rect(topleft=(100, 100)), 1
    )  # outline

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
