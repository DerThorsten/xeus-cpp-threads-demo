# xeus-cpp with threads

A JupyterLite site whose C++ kernel (xeus-cpp) is built with threads:
`std::thread`, `std::async`, mutexes and atomics in the browser.

**Not live yet.** The channel (`https://prefix.dev/emscripten-forge/7x-experimental`,
emscripten 7) gets xeus-cpp with threads with build 2. Until it is there,
`pixi run build` stops at the solve and nothing is deployed.

To switch the site on when the package exists:

1. in `.github/workflows/deploy.yml`, uncomment the line
   `push: {branches: [main]}`
2. once, in the settings of the repo: Pages, source "GitHub Actions"

Test it locally first:

    pixi run build
    pixi run serve
    pixi run -e test install-browser
    pixi run -e test check http://localhost:8000

(`pixi run serve 8765` for another port.)

- `content/cpp_threads.ipynb`: threads with a mutex and an atomic counter,
  output from threads, a thread that sleeps, `hardware_concurrency()`, more
  threads than the kernel has workers, a sum split over two and four threads,
  `std::async`.
- `environment.yml`: the packages of the kernel. Every package exists with and
  without threads; the line `emscripten-abi=*=pthreads_*` selects the flavor
  with threads.
- `isolate.py`: threads need a cross-origin isolated page; GitHub Pages cannot
  send the headers for that, so a service worker
  ([coi-serviceworker](https://github.com/gzuidhof/coi-serviceworker)) adds them.
  JupyterLite's own service worker is switched off in `jupyter-lite.json`.
- `check.py`: runs the notebook in a browser; fails on an error in a cell, and
  on a thread that died (visible only in the browser's console).

The kernel has 4 workers for threads: at most 4 threads at the same time (one
more is a `std::system_error`), and `hardware_concurrency()` is 2.

Known limit: a lambda written directly as the argument of a function template
in a top-level statement (`timed("x", [] { ... });`) can stop the kernel. Put
the lambda in a variable first, or the statement in a function.

The Python counterpart is [jax-threads-demo](https://github.com/DerThorsten/jax-threads-demo).
