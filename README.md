# xeus-cpp with threads

A JupyterLite site whose C++ kernel (xeus-cpp) is built with threads:
`std::thread`, `std::async`, mutexes and atomics in the browser.

**Not live yet.** The channel (`https://prefix.dev/emscripten-forge/7x-experimental`,
emscripten 7) has xeus-cpp only without threads; the build with threads is
being fixed. Until it is there, `pixi run build` stops at the solve and
nothing is deployed.

To switch the site on when the package exists:

1. in `.github/workflows/deploy.yml`, uncomment the line
   `push: {branches: [main]}`
2. once, in the settings of the repo: Pages, source "GitHub Actions"

Test it locally first:

    pixi run build
    pixi run serve
    pixi run -e test install-browser
    pixi run -e test check http://localhost:8000

- `content/cpp_threads.ipynb`: threads with a mutex and an atomic counter,
  and a sum split over four `std::async` tasks. Not run with threads yet.
- `environment.yml`: the packages of the kernel. Every package exists with and
  without threads; the line `emscripten-abi=*=pthreads_*` selects the flavor
  with threads.
- `isolate.py`: threads need a cross-origin isolated page; GitHub Pages cannot
  send the headers for that, so a service worker
  ([coi-serviceworker](https://github.com/gzuidhof/coi-serviceworker)) adds them.
  JupyterLite's own service worker is switched off in `jupyter-lite.json`.

Known limit: a thread can only run a function of an earlier cell. The Python
counterpart is [jax-threads-demo](https://github.com/DerThorsten/jax-threads-demo).
