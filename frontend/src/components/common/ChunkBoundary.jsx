import { Component } from "react";
import { isChunkError } from "@/lib/lazyRetry";

// 5S S3b: a screen whose code chunk can no longer be fetched (a new deploy replaced it, or the network stayed down)
// offers a reload instead of a blank page. Any other error goes on to the next boundary up.
export class ChunkBoundary extends Component {
  state = { err: null };

  static getDerivedStateFromError(err) {
    return { err };
  }

  render() {
    const { err } = this.state;
    if (!err) return this.props.children;
    if (!isChunkError(err)) throw err;
    return (
      <div
        className="mx-auto mt-16 max-w-md rounded-lg border bg-card p-6 text-center"
        data-testid="chunk-error"
      >
        <p className="text-base font-semibold">A new version is available — reload</p>
        <p className="mt-1 text-sm text-muted-foreground">
          This screen could not be loaded. Reloading fetches the latest version.
        </p>
        <button
          type="button"
          className="mt-4 rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground"
          onClick={() => window.location.reload()}
          data-testid="chunk-error-reload-btn"
        >
          Reload
        </button>
      </div>
    );
  }
}
