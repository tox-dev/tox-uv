Ignore a `TOX_UV_NO_PEP723` value that is not a boolean, with a warning, as tox does for its own flags; before, a value
such as `y` stopped every tox command with a `TypeError` traceback.
