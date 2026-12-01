# Day defaults to today's puzzle (AoC unlocks at midnight US Eastern)
DAY ?= $(shell TZ=America/New_York date +%d)
N   := $(shell echo $(DAY) | sed 's/^0*//')
D   := $(shell printf %02d $(N))
IN  := ../inputs/day$(D)$(if $(EX),.example,).txt

.PHONY: help new fetch py go progress

help:
	@echo "make new   [DAY=n]        create python + go starter files and fetch input"
	@echo "make fetch [DAY=n]        download input only"
	@echo "make py    [DAY=n] [EX=1] run python solution (EX=1 uses dayNN.example.txt)"
	@echo "make go    [DAY=n] [EX=1] run go solution"
	@echo "make progress            update README stars from your private leaderboard"
	@echo "DAY defaults to today ($(D))"

new:
	@mkdir -p go/day$(D)
	@test -e python/day$(D).py   || cp templates/day.py  python/day$(D).py
	@test -e go/day$(D)/main.go || cp templates/main.go go/day$(D)/main.go
	@echo "ready: python/day$(D).py  go/day$(D)/main.go"
	@$(MAKE) --no-print-directory fetch DAY=$(D)

fetch:
	@./scripts/fetch.sh $(N)

py:
	cd python && uv run day$(D).py $(IN)

go:
	cd go && go run ./day$(D) $(IN)

progress:
	@python3 scripts/progress.py
