# Fault-aware autoscaling: pilot

Pilot for the MSc research proposal "Fault-Aware Autoscaling for Microservices"
(Mbayadoum Allandiguim Nelson, MSc Computer Science, GCTU, CICS 605, December 2026).

Question: does the standard Kubernetes HPA scale out when a service is faulty rather
than overloaded, and can a simple request-rate rule tell the two apart?

## Environment
- Windows 11, Intel Core i7-8665U, 16 GB RAM, Docker Desktop 4.101.0 (WSL 2)
- minikube v1.39.0, Docker driver, Kubernetes v1.37.0, containerd 2.3.4, 4 CPUs, 8 GB
- Online Boutique (Google Cloud Platform), Chaos Mesh (Helm), Locust 2.48.0, Python 3.12

## Files
- `locustfile.py`: load pattern (MODE=load: 20 users, then 100 at minute 3; MODE=fault: 20 users throughout)
- `cpu-hog.yaml`: Chaos Mesh StressChaos on productcatalogservice
- `logger.py`: records HPA replicas and CPU every 15 s
- `probe-patch.json`: raises liveness/readiness probe timeouts to 5 s for slow-starting services
- `analyse.py`: computes the results table in Section 5 of the proposal
- `data/`: raw logger and Locust output for runs load1, fault1, load2, fault2

## Reproduce
Full commands are in Appendix A of the proposal. In short: start minikube, deploy
Online Boutique, enable metrics-server, create the HPAs (CPU 50%, 1-5 replicas),
install Chaos Mesh, then for each run start `logger.py` and Locust; in fault runs apply
`cpu-hog.yaml` about 3-4 minutes in. Wait until both HPAs are back to 1 replica between runs.
Run `python analyse.py` to regenerate the results.

## Result
The HPA scaled the faulty service from 1 to 4 replicas at unchanged traffic in both fault runs
(about 3x the extra replica-minutes of a load step). The rule labelled all 4 runs correctly.
