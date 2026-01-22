import os
import shutil
import subprocess
import textwrap

def run_cmd(cmd):
    print(f"  > {cmd}")
    return subprocess.run(cmd, shell=True, text=True, capture_output=True)

def ensure_folder(path):
    os.makedirs(path, exist_ok=True)

def write_file(path, content, force=False):
    if not force and os.path.exists(path):
        print(f"    ⏭️ {path} już istnieje - pomijam")
        return False
    ensure_folder(os.path.dirname(path) or ".")
    with open(path, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(content).lstrip())
    return True

def clean_and_fix_files():
    print("\n🛠️ KROK 1: Uporządkowanie projektu pod Vite + Vercel")

    # Struktura katalogów
    ensure_folder("src")
    ensure_folder("public")

    # Przenoszenie folderów z kodem
    code_folders = ["components", "services", "hooks", "utils", "assets", "styles", "lib"]
    for folder in code_folders:
        if os.path.isdir(folder) and not folder.startswith("src"):
            dest = os.path.join("src", folder)
            if os.path.exists(dest):
                shutil.rmtree(dest)
            shutil.copytree(folder, dest)
            print(f"    ✅ {folder}/ → src/{folder}/")

    # Przenoszenie plików TS/TSX
    root_files = ["App.tsx", "index.tsx", "main.tsx", "types.ts", "index.css", "App.css"]
    for f in root_files:
        if os.path.exists(f) and not f.startswith("src"):
            dest = os.path.join("src", f)
            shutil.copy2(f, dest)
            print(f"    ✅ {f} → src/{f}")

    # ========== KLUCZOWE PLIKI ==========

    # index.html (zawsze wymuszamy)
    print("\n    🔧 Naprawiam index.html")
    html = """
    <!DOCTYPE html>
    <html lang="pl">
      <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>BizNexus AI</title>
      </head>
      <body>
        <div id="root"></div>
        <script type="module" src="/src/main.tsx"></script>
      </body>
    </html>
    """
    write_file("index.html", html, force=True)
    print("    ✅ index.html → entry point /src/main.tsx")

    # main.tsx z error boundary
    print("\n    🔧 Tworzę/naprawiam src/main.tsx")
    main_tsx = """
    import React from "react";
    import ReactDOM from "react-dom/client";
    import App from "./App";
    import "./index.css";

    class ErrorBoundary extends React.Component<
      { children: React.ReactNode },
      { hasError: boolean; error?: Error }
    > {
      constructor(props: any) {
        super(props);
        this.state = { hasError: false };
      }

      static getDerivedStateFromError(error: Error) {
        return { hasError: true, error };
      }

      render() {
        if (this.state.hasError) {
          return (
            <div style={{
              minHeight: "100vh",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "center",
              background: "#1a1a2e",
              color: "#eee",
              fontFamily: "monospace",
              padding: "2rem"
            }}>
              <h1 style={{ color: "#ff6b6b", marginBottom: "1rem" }}>
                ⚠️ Błąd w aplikacji
              </h1>
              <pre style={{
                background: "#0f0f1e",
                padding: "1rem",
                borderRadius: "8px",
                maxWidth: "90%",
                overflow: "auto"
              }}>
                {this.state.error?.toString()}
              </pre>
              <p style={{ marginTop: "1rem", opacity: 0.7 }}>
                Sprawdź konsolę DevTools (F12) po więcej szczegółów
              </p>
            </div>
          );
        }
        return this.props.children;
      }
    }

    const root = document.getElementById("root");
    if (!root) throw new Error("Element #root nie istnieje w DOM");

    ReactDOM.createRoot(root).render(
      <React.StrictMode>
        <ErrorBoundary>
          <App />
        </ErrorBoundary>
      </React.StrictMode>
    );
    """
    write_file("src/main.tsx", main_tsx, force=True)
    print("    ✅ src/main.tsx z Error Boundary")

    # App.tsx - NIE nadpisujemy jeśli istnieje
    if not os.path.exists("src/App.tsx"):
        print("\n    🔧 Brak src/App.tsx - tworzę fallback")
        app_tsx = """
        import React from "react";

        const App: React.FC = () => {
          return (
            <div style={{
              minHeight: "100vh",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "center",
              background: "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
              color: "#fff",
              fontFamily: "system-ui, sans-serif",
              textAlign: "center",
              padding: "2rem"
            }}>
              <h1 style={{ fontSize: "3rem", marginBottom: "1rem", textShadow: "2px 2px 4px rgba(0,0,0,0.3)" }}>
                🚀 BizNexus AI
              </h1>
              <p style={{ fontSize: "1.2rem", maxWidth: 600, lineHeight: 1.6, opacity: 0.95 }}>
                Aplikacja działa poprawnie! Deployment na Vercel zakończony sukcesem.
              </p>
              <p style={{ marginTop: "2rem", fontSize: "0.9rem", opacity: 0.8 }}>
                Możesz teraz zaimportować swoje komponenty do tego App.tsx
              </p>
            </div>
          );
        };

        export default App;
        """
        write_file("src/App.tsx", app_tsx)
        print("    ✅ Utworzono fallback App.tsx")
    else:
        print("    ✅ src/App.tsx już istnieje - zostawiam oryginalny")

    # index.css
    if not os.path.exists("src/index.css"):
        index_css = """
        * {
          margin: 0;
          padding: 0;
          box-sizing: border-box;
        }
        body {
          background: #020817;
          color: #e5e7eb;
          font-family: system-ui, -apple-system, sans-serif;
        }
        #root {
          min-height: 100vh;
        }
        """
        write_file("src/index.css", index_css)
        print("    ✅ Utworzono src/index.css")

    # vite.config.ts
    print("\n    🔧 Tworzę vite.config.ts")
    vite_cfg = """
    import { defineConfig } from "vite";
    import react from "@vitejs/plugin-react";
    import path from "path";

    export default defineConfig({
      plugins: [react()],
      resolve: {
        alias: {
          "@": path.resolve(__dirname, "./src")
        }
      },
      base: "/",
      build: {
        outDir: "dist",
        emptyOutDir: true,
        sourcemap: false,
        rollupOptions: {
          output: {
            manualChunks: {
              vendor: ["react", "react-dom"]
            }
          }
        }
      }
    });
    """
    write_file("vite.config.ts", vite_cfg, force=True)
    print("    ✅ vite.config.ts gotowy")

    # tsconfig.json
    print("\n    🔧 Tworzę tsconfig.json")
    tsconfig = """
    {
      "compilerOptions": {
        "target": "ES2020",
        "useDefineForClassFields": true,
        "lib": ["ES2020", "DOM", "DOM.Iterable"],
        "module": "ESNext",
        "skipLibCheck": true,
        "moduleResolution": "bundler",
        "allowImportingTsExtensions": true,
        "resolveJsonModule": true,
        "isolatedModules": true,
        "noEmit": true,
        "jsx": "react-jsx",
        "strict": true,
        "noUnusedLocals": false,
        "noUnusedParameters": false,
        "noFallthroughCasesInSwitch": true,
        "baseUrl": ".",
        "paths": {
          "@/*": ["./src/*"]
        }
      },
      "include": ["src"],
      "references": [{ "path": "./tsconfig.node.json" }]
    }
    """
    write_file("tsconfig.json", tsconfig, force=True)

    # tsconfig.node.json
    tsconfig_node = """
    {
      "compilerOptions": {
        "composite": true,
        "skipLibCheck": true,
        "module": "ESNext",
        "moduleResolution": "bundler",
        "allowSyntheticDefaultImports": true
      },
      "include": ["vite.config.ts"]
    }
    """
    write_file("tsconfig.node.json", tsconfig_node, force=True)
    print("    ✅ tsconfig.json + tsconfig.node.json")

    # package.json
    print("\n    🔧 Tworzę package.json")
    package_json = """
    {
      "name": "biznexus-ai",
      "version": "0.0.0",
      "private": true,
      "type": "module",
      "scripts": {
        "dev": "vite",
        "build": "tsc && vite build",
        "preview": "vite preview"
      },
      "dependencies": {
        "react": "^18.3.1",
        "react-dom": "^18.3.1"
      },
      "devDependencies": {
        "@types/node": "^22.10.5",
        "@types/react": "^18.3.18",
        "@types/react-dom": "^18.3.5",
        "@vitejs/plugin-react": "^4.3.4",
        "typescript": "^5.7.3",
        "vite": "^6.4.1"
      }
    }
    """
    write_file("package.json", package_json, force=True)
    print("    ✅ package.json gotowy")

    print("\n✅ Wszystkie pliki konfiguracyjne gotowe!")

def setup_git_and_deploy():
    print("\n🚀 KROK 2: Git + GitHub + Vercel")

    repo_name = input("Podaj nazwę repozytorium: ").strip()
    if not repo_name:
        print("❌ Brak nazwy!")
        return

    # Cleanup
    if os.path.exists(".git"):
        run_cmd("attrib -h -r -s .git /s /d")
        run_cmd("rd /s /q .git")

    run_cmd("git init")
    run_cmd("git add .")
    run_cmd('git commit -m "Full Vite + Vercel setup with error handling"')
    run_cmd("git branch -M main")

    print(f"\n📦 Tworzę '{repo_name}' i pushuję...")
    result = run_cmd(f"gh repo create {repo_name} --public --source=. --remote=origin --push")
    
    if result.returncode == 0:
        print("\n✅ Repozytorium utworzone i wypchnięte!")
        print("   Importuj w Vercel: Build Command = npm run build, Output = dist")
    else:
        print(f"❌ Błąd: {result.stderr}")

if __name__ == "__main__":
    clean_and_fix_files()
    setup_git_and_deploy()
    input("\n✅ Gotowe! Naciśnij Enter...")
