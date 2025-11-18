# Git Setup - Subir Python Backend a tu Repositorio

## ✅ Estado Actual

Ya tienes:
- ✅ Git inicializado
- ✅ Rama `main` creada
- ✅ Primer commit realizado
- ✅ `.gitignore` configurado
- ✅ Proyecto renombrado a `python-backend`

---

## 📦 Paso 1: Renombrar la Carpeta del Proyecto (Opcional)

Si quieres que la carpeta también se llame `python-backend`:

```bash
# Ir al directorio padre
cd /Users/nicanormorenodipietro/Documents

# Renombrar la carpeta
mv new-project python-backend

# Entrar a la nueva carpeta
cd python-backend
```

---

## 🌐 Paso 2: Crear el Repositorio Remoto

### Opción A: GitHub

1. Ve a [github.com](https://github.com)
2. Haz clic en el botón **"New repository"** (esquina superior derecha)
3. Configura el repositorio:
   - **Repository name:** `python-backend`
   - **Description:** "Django REST API backend for property rental platform"
   - **Visibility:** Public o Private (según prefieras)
   - **⚠️ NO inicialices con README, .gitignore o license** (ya los tienes)
4. Haz clic en **"Create repository"**

### Opción B: GitLab

1. Ve a [gitlab.com](https://gitlab.com)
2. Haz clic en **"New project"**
3. Selecciona **"Create blank project"**
4. Configura:
   - **Project name:** `python-backend`
   - **Project description:** "Django REST API backend for property rental platform"
   - **Visibility:** Private o Public
   - **⚠️ Desmarca "Initialize repository with a README"**
5. Haz clic en **"Create project"**

---

## 🔗 Paso 3: Conectar tu Repositorio Local con el Remoto

Después de crear el repositorio, te darán comandos. Usa estos:

### Para GitHub:

```bash
# Agregar el remoto (reemplaza TU_USUARIO con tu username de GitHub)
git remote add origin https://github.com/TU_USUARIO/python-backend.git

# Verificar que se agregó correctamente
git remote -v

# Subir el código
git push -u origin main
```

### Para GitLab:

```bash
# Agregar el remoto (reemplaza TU_USUARIO con tu username de GitLab)
git remote add origin https://gitlab.com/TU_USUARIO/python-backend.git

# Verificar que se agregó correctamente
git remote -v

# Subir el código
git push -u origin main
```

### Para otro servicio (Bitbucket, Azure DevOps, etc.):

```bash
# Agregar el remoto (usa la URL que te proporcione tu servicio)
git remote add origin https://tu-servicio.com/TU_USUARIO/python-backend.git

# Verificar
git remote -v

# Subir
git push -u origin main
```

---

## 🔐 Autenticación

### GitHub (Token de Acceso Personal)

Si GitHub te pide autenticación:

1. Ve a **Settings → Developer settings → Personal access tokens → Tokens (classic)**
2. Genera un nuevo token con permisos de `repo`
3. Copia el token
4. Úsalo como contraseña cuando hagas `git push`

**O mejor aún, usa SSH:**

```bash
# Generar llave SSH (si no tienes una)
ssh-keygen -t ed25519 -C "tu-email@example.com"

# Copiar la llave pública
cat ~/.ssh/id_ed25519.pub

# Agregar la llave en GitHub: Settings → SSH and GPG keys → New SSH key
# Pegar la llave y guardar

# Cambiar el remoto a SSH
git remote set-url origin git@github.com:TU_USUARIO/python-backend.git
```

---

## 📝 Comandos Útiles para el Día a Día

### Ver el estado de los archivos

```bash
git status
```

### Agregar cambios

```bash
# Agregar todos los cambios
git add .

# O agregar archivos específicos
git add archivo.py
```

### Hacer commit

```bash
git commit -m "Descripción de los cambios"
```

### Subir cambios al repositorio remoto

```bash
# Primera vez (ya hecho con -u origin main)
git push

# Si hay conflictos, primero hacer pull
git pull origin main
```

### Ver el historial de commits

```bash
git log --oneline
```

### Ver branches

```bash
# Listar branches locales
git branch

# Listar branches remotas
git branch -r

# Crear una nueva branch
git checkout -b feature/nueva-caracteristica

# Cambiar a una branch existente
git checkout main
```

### Ver diferencias

```bash
# Ver cambios no committeados
git diff

# Ver cambios entre commits
git diff HEAD~1 HEAD
```

---

## 🏷️ Paso 4: Crear Tags para Versiones (Opcional)

Es buena práctica etiquetar versiones:

```bash
# Crear un tag para la versión inicial
git tag -a v1.0.0 -m "Initial release with property rental API"

# Subir el tag al remoto
git push origin v1.0.0

# O subir todos los tags
git push --tags
```

---

## 📂 Estructura del Proyecto en GitHub

Una vez subido, tu repositorio se verá así:

```
python-backend/
├── 📄 README.md                  # Se mostrará en la página principal
├── 📁 apps/                      # Código de la aplicación
├── 📁 config/                    # Configuración de Django
├── 📄 requirements.txt           # Dependencias
├── 📄 docker-compose.yml         # Docker setup
├── 📄 .gitignore                 # Archivos ignorados
└── 📚 [Documentación .md]        # Guías y documentos
```

---

## ✨ Paso 5: Crear un README.md Atractivo (Opcional)

Tu `README.md` actual es bueno, pero puedes mejorarlo agregando:

- Badges (build status, coverage, etc.)
- Screenshots o GIFs de la API
- Enlace a la documentación de Swagger
- Contributing guidelines
- License

Ejemplo de badges para agregar al inicio del README:

```markdown
![Django](https://img.shields.io/badge/Django-5.0-green)
![Python](https://img.shields.io/badge/Python-3.11+-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)
```

---

## 🚀 Workflow Recomendado

### Para nuevas características:

```bash
# 1. Crear una branch
git checkout -b feature/nombre-feature

# 2. Hacer cambios y commits
git add .
git commit -m "Add: nueva característica"

# 3. Subir la branch
git push -u origin feature/nombre-feature

# 4. En GitHub/GitLab, crear un Pull Request/Merge Request
# 5. Después de revisar, mergear a main
# 6. Actualizar tu local
git checkout main
git pull origin main
```

---

## 🔥 Comandos de Emergencia

### Deshacer el último commit (mantener cambios)

```bash
git reset --soft HEAD~1
```

### Deshacer cambios no committeados

```bash
git checkout -- archivo.py
```

### Ver qué archivos se están ignorando

```bash
git status --ignored
```

### Limpiar archivos no rastreados

```bash
# Ver qué se eliminará
git clean -n

# Eliminar archivos no rastreados
git clean -f
```

---

## 📊 Verificar que todo está bien

```bash
# Ver el estado
git status

# Ver los remotes configurados
git remote -v

# Ver el historial
git log --oneline --graph --all

# Ver las branches
git branch -a
```

---

## ✅ Checklist Final

- [ ] Repositorio remoto creado (GitHub/GitLab)
- [ ] Remoto agregado con `git remote add origin URL`
- [ ] Código subido con `git push -u origin main`
- [ ] README.md visible en la página principal
- [ ] `.gitignore` funcionando (venv/ y logs/ no se suben)
- [ ] Repositorio es privado/público según tu preferencia

---

## 🎯 Siguiente Paso

Una vez que hayas subido el código, puedes:

1. **Configurar CI/CD** (GitHub Actions, GitLab CI)
2. **Agregar badges** al README
3. **Configurar pre-commit hooks** para validación
4. **Agregar más documentación** en el Wiki del repositorio
5. **Invitar colaboradores** si trabajas en equipo

---

## 💡 Recursos Adicionales

- [Git Cheat Sheet](https://education.github.com/git-cheat-sheet-education.pdf)
- [GitHub Docs](https://docs.github.com)
- [GitLab Docs](https://docs.gitlab.com)
- [Git Best Practices](https://sethrobertson.github.io/GitBestPractices/)

---

¡Listo! Tu backend está configurado y listo para colaboración en equipo. 🚀

