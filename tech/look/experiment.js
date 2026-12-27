// Tells the page around it how tall the experiment is.
addEventListener("load", () => new ResizeObserver(() => parent.postMessage({ height: document.body.offsetHeight }, "*")).observe(document.body));
