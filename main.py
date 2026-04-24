from utils import FPS, SCENES, clock, pygame, screen, state

running = True
while running:
    dt = clock.tick(FPS)
    handle, update, draw = SCENES[state['scene']]
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        else:
            handle(event)
    update(dt)
    draw(screen)
    pygame.display.flip()
pygame.quit()