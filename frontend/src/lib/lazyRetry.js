import { lazy } from "react";

// 5S S3b: a lazy route chunk that fails to load (flaky network, or offline) is retried once the browser is online;
// only after the retries does it surface as a chunk error (see ChunkBoundary: "A new version is available").
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const online = () =>
  navigator.onLine
    ? Promise.resolve()
    : new Promise((r) => window.addEventListener("online", r, { once: true }));

export async function loadChunk(factory, tries = 3) {
  for (let i = 0; ; i++) {
    try {
      return await factory();
    } catch (e) {
      if (i >= tries - 1) {
        e.chunkFailed = true;
        throw e;
      }
      await online();
      await wait(800 * (i + 1));
    }
  }
}

export const lazyRetry = (factory) => lazy(() => loadChunk(factory));

export const isChunkError = (e) =>
  Boolean(
    e &&
      (e.chunkFailed ||
        e.name === "ChunkLoadError" ||
        /Loading (CSS )?chunk/i.test(e.message || "")),
  );
