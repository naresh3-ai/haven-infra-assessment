# TERMINAL_LOG

`kubectl -n haven describe pod -l app=photo-api` before and after the `k8s/` fixes.

## Before

```
Name:             photo-api-79bbb4455c-mt68b
Namespace:        haven
Priority:         0
Service Account:  photo-api
Node:             haven-control-plane/172.18.0.2
Start Time:       Thu, 03 Dec 2026 12:42:57 +0530
Labels:           app=photo-api
                  pod-template-hash=79bbb4455c
Annotations:      <none>
Status:           Running
IP:               10.244.0.5
IPs:
  IP:           10.244.0.5
Controlled By:  ReplicaSet/photo-api-79bbb4455c
Containers:
  photo-api:
    Container ID:   containerd://22432884841d9a933f7a486270f98630bc6cd26f8b373cc1852de85610034193
    Image:          haven/photo-api:dev
    Image ID:       docker.io/library/import-2026-12-03@sha256:35e09136728e2d589e9fe17800a5904a49740510f2db8d84058b56ddd120856b
    Port:           8080/TCP
    Host Port:      0/TCP
    State:          Running
      Started:      Thu, 03 Dec 2026 12:42:58 +0530
    Ready:          False
    Restart Count:  0
    Liveness:       http-get http://:8080/health delay=5s timeout=1s period=5s #success=1 #failure=3
    Readiness:      http-get http://:8080/health delay=0s timeout=1s period=5s #success=1 #failure=3
    Environment:    <none>
    Mounts:
      /var/run/secrets/kubernetes.io/serviceaccount from kube-api-access-kx9hf (ro)
Conditions:
  Type                        Status
  PodReadyToStartContainers   True
  Initialized                 True
  Ready                       False
  ContainersReady             False
  PodScheduled                True
Volumes:
  kube-api-access-kx9hf:
    Type:                    Projected (a volume that contains injected data from multiple sources)
    TokenExpirationSeconds:  3607
    ConfigMapName:           kube-root-ca.crt
    Optional:                false
    DownwardAPI:             true
QoS Class:                   BestEffort
Node-Selectors:              <none>
Tolerations:                 node.kubernetes.io/not-ready:NoExecute op=Exists for 300s
                             node.kubernetes.io/unreachable:NoExecute op=Exists for 300s
Events:
  Type     Reason     Age               From               Message
  ----     ------     ----              ----               -------
  Normal   Scheduled  21s               default-scheduler  Successfully assigned haven/photo-api-79bbb4455c-mt68b to haven-control-plane
  Normal   Pulled     20s               kubelet            Container image "haven/photo-api:dev" already present on machine and can be accessed by the pod
  Normal   Created    20s               kubelet            Container created
  Normal   Started    20s               kubelet            Container started
  Warning  Unhealthy  20s               kubelet            Readiness probe failed: Get "http://10.244.0.5:8080/health": dial tcp 10.244.0.5:8080: connect: connection refused
  Warning  Unhealthy  5s (x4 over 19s)  kubelet            Readiness probe failed: HTTP probe failed with statuscode: 404
  Warning  Unhealthy  5s (x3 over 15s)  kubelet            Liveness probe failed: HTTP probe failed with statuscode: 404
  Normal   Killing    5s                kubelet            Container photo-api failed liveness probe, will be restarted
```

## After

```
Name:             photo-api-55fcf8c694-75wwt
Namespace:        haven
Priority:         0
Service Account:  photo-api
Node:             haven-control-plane/172.18.0.2
Start Time:       Thu, 03 Dec 2026 12:43:43 +0530
Labels:           app=photo-api
                  pod-template-hash=55fcf8c694
Annotations:      <none>
Status:           Running
IP:               10.244.0.6
IPs:
  IP:           10.244.0.6
Controlled By:  ReplicaSet/photo-api-55fcf8c694
Containers:
  photo-api:
    Container ID:   containerd://372876a330dca4ac52bf025656ff203c96b1fb5365221378b68926741b5f564b
    Image:          haven/photo-api:dev
    Image ID:       docker.io/library/import-2026-12-03@sha256:35e09136728e2d589e9fe17800a5904a49740510f2db8d84058b56ddd120856b
    Port:           8080/TCP
    Host Port:      0/TCP
    State:          Running
      Started:      Thu, 03 Dec 2026 12:43:43 +0530
    Ready:          True
    Restart Count:  0
    Liveness:       http-get http://:8080/healthz delay=5s timeout=1s period=5s #success=1 #failure=3
    Readiness:      http-get http://:8080/ready delay=0s timeout=1s period=5s #success=1 #failure=3
    Environment:    <none>
    Mounts:
      /var/run/secrets/kubernetes.io/serviceaccount from kube-api-access-kxn65 (ro)
Conditions:
  Type                        Status
  PodReadyToStartContainers   True
  Initialized                 True
  Ready                       True
  ContainersReady             True
  PodScheduled                True
Volumes:
  kube-api-access-kxn65:
    Type:                    Projected (a volume that contains injected data from multiple sources)
    TokenExpirationSeconds:  3607
    ConfigMapName:           kube-root-ca.crt
    Optional:                false
    DownwardAPI:             true
QoS Class:                   BestEffort
Node-Selectors:              <none>
Tolerations:                 node.kubernetes.io/not-ready:NoExecute op=Exists for 300s
                             node.kubernetes.io/unreachable:NoExecute op=Exists for 300s
Events:
  Type     Reason     Age   From               Message
  ----     ------     ----  ----               -------
  Normal   Scheduled  31s   default-scheduler  Successfully assigned haven/photo-api-55fcf8c694-75wwt to haven-control-plane
  Normal   Pulled     31s   kubelet            Container image "haven/photo-api:dev" already present on machine and can be accessed by the pod
  Normal   Created    31s   kubelet            Container created
  Normal   Started    31s   kubelet            Container started
  Warning  Unhealthy  31s   kubelet            Readiness probe failed: Get "http://10.244.0.6:8080/ready": dial tcp 10.244.0.6:8080: connect: connection refused
```
