# Snake Moderno

Un juego de Snake modernizado desarrollado en Python con Pygame. Incluye características avanzadas como múltiples mundos, temas visuales, sistema de física para colisiones, túneles de teletransporte y dificultad progresiva.

## Características

*   **Múltiples Mundos**:
    *   *Clásico*: El juego de siempre.
    *   *Bosque Místico*: Obstáculos naturales.
    *   *Mazmorra Oscura*: Túneles de teletransporte que cambian de posición dinámicamente cada 10 segundos.
    *   *Arrecife Coral*: Navega entre peligros marinos.
*   **Temas Visuales**: Personaliza la apariencia con temas como Clásico, Dark Mode, Neon, Retro, y más.
*   **Mecánicas Avanzadas**:
    *   **Velocidad Progresiva**: El juego se acelera gradualmente a medida que comes.
    *   **Túneles**: Teletransportate de un lado a otro del mapa (en mundos específicos).
    *   **Física de Muerte**: Animaciones de colisión con partículas y efectos de rebote.
*   **Sistema de Progresión**: Desbloquea nuevos mundos alcanzando puntuaciones altas.
*   **Highscore**: Guarda tu mejor puntuación localmente.

## Requisitos

*   Python 3.x
*   pygame-ce (Community Edition)

## Instalación

1.  **Clonar o descargar** el repositorio en tu máquina local.

2.  **Instalar dependencias**:
    Abre una terminal en la carpeta del proyecto y ejecuta:
    ```bash
    pip install -r requirements.txt
    ```

## Cómo Jugar

1.  **Ejecutar el juego**:
    ```bash
    python snake.py
    ```

2.  **Controles en el Menú**:
    *   Usa el ratón para seleccionar opciones (Jugar, Dificultad, Ajustes, Mundos).

3.  **Controles en el Juego**:
    *   **Flechas de Dirección**: Mover la serpiente (Arriba, Abajo, Izquierda, Derecha).
    *   **Q**: Salir al menú principal (durante el juego) o Salir del juego (en Game Over).
    *   **C**: Jugar de nuevo inmediatamente (en pantalla de Game Over).

## Estructura del Proyecto

*   `snake.py`: Punto de entrada y lógica principal del bucle de juego.
*   `ui.py`: Gestión de la interfaz de usuario, menús, renderizado y efectos visuales.
*   `worlds.py`: Definición de mundos, obstáculos y lógica de regeneración de niveles.
*   `settings.py`: Configuraciones globales, colores y constantes.
