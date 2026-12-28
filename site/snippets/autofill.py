from machi_postal import autocomplete

form = {"prefecture": "", "city": "", "town": ""}
filled = dict(form)


# An empty result clears only what the last search filled in, never what the user typed.
def fill(code):
    address = autocomplete(code)
    if address is None:
        return
    for name in form:
        value = getattr(address, name)
        if value or form[name] == filled[name]:
            form[name] = value
        filled[name] = value


def show():
    print(" ".join(f'{name}="{value}"' for name, value in form.items()))


fill("100-0001")
show()
fill("011-0951")  # several towns
show()
form["town"] = "土崎港古川町"  # typed by the user
fill("０１１－０９５１")  # the same code, typed again
show()
