# Frontend del simulador

Aplicacion Vue 3 + Ionic basada en el prototipo visual de Figma.

```bash
npm install
cp .env.example .env
npm run dev
```

El backend debe estar disponible en la URL de `VITE_API_URL`. Para generar una
compilacion de produccion:

```bash
npm run build
```

La simulacion se ejecuta exclusivamente en FastAPI. El frontend valida los campos,
adapta el formulario al contrato HTTP y presenta resultados, vector de estado y la
tabla didactica de Euler.
