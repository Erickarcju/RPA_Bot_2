from os import path, getcwd, listdir


def load_images():
    images_path = path.join(getcwd(), "src", "images")
    files = listdir(images_path)
    images = {}

    split = lambda text: text.lower().split(" ")
    join = lambda list_text: "_".join(list_text)

    for file in files:
        name = join(split(file))[:-4]
        images[name] = path.join(images_path, file)

    return images
