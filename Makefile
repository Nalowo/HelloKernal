KDIR ?= /lib/modules/$(shell uname -r)/build
SRC  := $(abspath src)
BUILD := $(abspath build)

.PHONY: all clean format check

all:
	$(MAKE) -C $(KDIR) M=$(SRC) MO=$(BUILD) modules

clean:
	$(MAKE) -C $(KDIR) M=$(SRC) MO=$(BUILD) clean

format:
	clang-format -i src/*.c

check:
	python3 check.py