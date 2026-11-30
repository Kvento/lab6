# lab6

## Тема

Календарь ухода за растениями.

## Описание

Приложение позволяет вести календарь полива растений. В нём пользователь может:
- добавить растение
- указать периодичность полива
- посмотреть дату последнего и следующего полива
- отметить выполненный полив
- удалить растение

После отметки полива дата следующего ухода рассчитывается автоматически. 
При этом дата следующего полива расчитывается с последнего указанного дня полива.

## Используемые технологии

- python
- fastapi
- sqlite
- html
- css
- javascript
- pytest
- docker
- github actions
- openapi
- swagger ui
- github pages
- github container registry

## API

- `GET /api/plants` - получить список растений;
- `POST /api/plants` - добавить растение;
- `POST /api/plants/{id}/water` - отметить полив;
- `DELETE /api/plants/{id}` - удалить растение.

Документация API: https://kvento.github.io/lab6/

## Локальный запуск

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000


