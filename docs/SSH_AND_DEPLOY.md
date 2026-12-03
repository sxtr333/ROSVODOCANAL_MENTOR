# SSH и Deploy key для sxtr333

## Уже работает на этом ПК

Ключ **`~/.ssh/id_ed25519_github_sxtr1`** успешно читает репозитории `sxtr333/ROSVODOCANAL_*`.

Публичная часть (можно добавить в GitHub → **Settings → SSH and GPG keys** или как **Deploy key** с **Allow write access**):

```
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIDZpxqwvTSgPjGd7b9ju4l7koYyxjY8Z4YJ2tPs8Ud2x sxtr1@github-vitamind
```

### Push в оба личных репо (отдельные deploy keys)

Ключ `sxtr1` уже занят другим репо (GitHub: один deploy key = один репозиторий).
Используй **новые** ключи (созданы на vitamind):

| Репо | Публичный ключ | Приватный (только на ПК) |
|------|----------------|---------------------------|
| ROSVODOCANAL_MENTOR | `~/.ssh/id_ed25519_rosvodo_mentor.pub` | `~/.ssh/id_ed25519_rosvodo_mentor` |
| ROSVODOCANAL_PRESENTATOR | `~/.ssh/id_ed25519_rosvodo_presentator.pub` | `~/.ssh/id_ed25519_rosvodo_presentator` |

В GitHub: **Settings → Deploy keys → Add** — вставить `.pub`, **Allow write access** ✓

```bash
export GIT_SSH_COMMAND='ssh -i ~/.ssh/id_ed25519_rosvodo_mentor -o IdentitiesOnly=yes'
git -C /home/vitamind/my_project/MENTOR_PRESENTATOR/mentor push origin main

export GIT_SSH_COMMAND='ssh -i ~/.ssh/id_ed25519_rosvodo_presentator -o IdentitiesOnly=yes'
git -C /home/vitamind/my_project/MENTOR_PRESENTATOR/presentator push origin main
```

### Deploy key (отдельный репозиторий = отдельный ключ)

GitHub позволяет один deploy key только на **один** репозиторий. Для второго репо — второй ключ:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_rosvodo_mentor -C "rosvodo-mentor-deploy"
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_rosvodo_presentator -C "rosvodo-presentator-deploy"
```

Добавить `.pub` в каждый репозиторий с галкой **Allow write access**.

**Приватный ключ в чат не пересылаем** — он остаётся только на машине (`~/.ssh/id_ed25519_*` без расширения `.pub`).

## Закрытые репо УИИ

`AIUniverstorage/PRESENTER` и `AIUniverstorage/MENTOR` с ключом `sxtr1` пока **404** — нужно принять приглашение на почту `rost_book@mail.ru` или написать тимлиду (см. README в репо).