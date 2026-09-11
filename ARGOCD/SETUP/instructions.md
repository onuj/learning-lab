# INITIAL SETUP

Install the right tools

```bash
brew install kind kubectl argocd helm kustomize jq
brew install derailed/k9s/k9s
```
Customize the vim for less headache! Add this into ~/.vimrc
```
autocmd FileType yaml setlocal ts=2 sts=2 sw=2 expandtab indentkeys-=0# indentkeys-=<:>
set cursorline
```
Run these commands to setup kubernetes components for argocd
```bash
kind create cluster --name argo-lab
kubectl create namespace argocd
kubectl apply --server-side -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl -n argocd rollout status deploy/argocd-server
``` 

Get into argocd
```bash
kubectl -n argocd port-forward svc/argocd-server 8080:443 &
argocd admin initial-password -n argocd
argocd login localhost:8080 --username admin --insecure
```
