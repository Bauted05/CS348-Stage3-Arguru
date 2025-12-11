.PHONY: seed
seed:
	python manage.py loaddata core/fixtures/seed.json

.PHONY: flush
flush:
	python manage.py flush --no-input

.PHONY: reset
reset: flush seed

.PHONY: runserver
runserver:
	python manage.py runserver localhost:8000

.PHONY: migrations
migrations:
	python manage.py makemigrations

.PHONY: migrate
migrate:
	python manage.py migrate

.PHONY: superuser
superuser:
	python manage.py createsuperuser

