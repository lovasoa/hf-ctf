.PHONY: check build start shell reset destroy release

check:
	./ctfctl check

build:
	./ctfctl build

start:
	./ctfctl start

shell:
	./ctfctl shell

reset:
	./ctfctl reset

destroy:
	./ctfctl destroy

release:
	./ctfctl release
