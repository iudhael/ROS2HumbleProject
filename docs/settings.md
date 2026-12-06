
## 1. Prérequis

- Ubuntu 22.04
- ROS 2 Humble
- Colcon
- Rosdep


## 2. Cloner les dépôts

### ROS2HumbleProject

```bash

git clone https://github.com/iudhael/ROS2HumbleProject.git
```

### Explore Lite

Le package **Explore Lite** est utilisé pour assurer la fonctionnalité d'exploration autonome du robot. Il permet notamment d'identifier les frontières entre les zones connues et inconnues d'une carte afin de guider le robot dans l'exploration de son environnement.

Depuis le répertoire `src` du workspace ROS 2 :

```bash
cd ~/Bureau/projets/ROS2/ROS2HumbleProject/ws/test_ws/src

git clone https://github.com/robo-friends/m-explore-ros2.git
```

### 3. Installer les dépendances

Revenir à la racine du workspace et charger l'environnement ROS 2 Humble :

```bash
cd ~/Bureau/projets/ROS2/ROS2HumbleProject

source /opt/ros/humble/setup.bash

cd ws/test_ws
```

Installer les dépendances nécessaires aux packages :

```bash
rosdep install --from-paths src --ignore-src -r -y
```

### 4. Compiler le workspace

Compiler l'ensemble des packages du workspace :

```bash
colcon build --symlink-install
```

### 5. Charger l'environnement du workspace

Après la compilation, exécuter :

```bash
source install/setup.bash
```

Pour éviter de répéter ces commandes à chaque nouveau terminal, il est possible de les ajouter au fichier `~/.bashrc` :

```bash
source /opt/ros/humble/setup.bash
source ~/Bureau/projets/ROS2/ROS2HumbleProject/ws/test_ws/install/setup.bash
```

### 6. Vérifier l'installation

Pour vérifier que les packages Explore Lite sont disponibles :

```bash
ros2 pkg list | grep -E 'explore|map_merge'
```

Si l'installation est correcte, les packages correspondants doivent apparaître dans la liste.

**Remarque :** Explore Lite est hébergé dans un dépôt Git externe. Il n'est donc pas inclus directement dans ce dépôt. Son clonage est nécessaire pour utiliser les fonctionnalités d'exploration autonome.