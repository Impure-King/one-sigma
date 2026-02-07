export { };

declare global {
    interface Window {
        electronAPI?: {
            checkBackendStatus: () => Promise<any>;
        };
    }
}
