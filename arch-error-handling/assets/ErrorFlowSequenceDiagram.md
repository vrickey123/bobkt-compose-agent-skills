```mermaid
sequenceDiagram
    autonumber
    actor User
    participant UI as Compose UI / Screen
    participant VM as ViewModel (StateFlow)
    participant Obs as NetworkObserver
    participant Repo as Repository (runNetworkCatching)
    participant Net as OkHttp RetryInterceptor
    participant API as Backend REST API

    Note over UI,API: Scenario 1: Transient Infrastructure Failure (5xx / Timeout)
    VM->>Repo: refresh()
    Repo->>Net: GET /v1/items
    Net->>API: HTTP Request
    API-->>Net: 503 Service Unavailable
    Note over Net: Calculate exponential backoff plus jitter
    Net->>API: Retry 1 (with backoff)
    API-->>Net: 200 OK (Recovered)
    Net-->>Repo: 200 OK (Transient failure absorbed)
    Repo-->>VM: Emits updated items to L1/L2

    Note over UI,API: Scenario 2: Permanent Domain Failure (4xx Client Error)
    VM->>Repo: getItemDetail("bad-id")
    Repo->>Net: GET /v1/items/bad-id
    Net->>API: HTTP Request
    API-->>Net: 404 Not Found
    Note over Net: 4xx is permanent - DO NOT RETRY
    Net-->>Repo: 404 HttpException
    Note over Repo: runNetworkCatching maps 404 to DomainError.NotFound
    Repo-->>VM: Failure(DomainError.NotFound)
    VM-->>UI: UiState.Error("Item not found")

    Note over UI,API: Scenario 3: Device Connectivity Loss (Session State)
    Note over Obs: ConnectivityManager detects offline
    Obs-->>VM: emits isOnline = false
    VM-->>UI: UiState(isOfflineBannerVisible = true)
    UI-->>User: Renders non-blocking offline banner and reads cached L2 data
```
