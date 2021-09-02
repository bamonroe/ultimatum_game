def final_payment_text(task_name, fpay):
    return task_name + ": " + fpay["currency"] + str(fpay["amounts"][0])

def source_for_page(htname):
    # Needed to source for page
    source =  "<link rel=\"stylesheet\" href=\"/static/" + htname + "/ultimatum_game.css\"/>"
    source += "<script type=\"text/javascript\" src=\"/static/" + htname + "/ultimatum_game.js\"></script>"
    source += "<script>" + htname + " = ug_ns;</script>\n"
    return source

def set_default_vals(po, tname):
    pvars = po.participant.vars
    svars = po.session.vars

    # Get the general config file for the participant
    if tname + "_config_dat" not in pvars:
        if tname + "_config" not in pvars:
            print("'" + tname + "_gen_config' not in the participant vars, using default")
            dat = svars[tname + "_configs"]["default"]
        else:
            dat = svars[tname + "_configs"][pvars[tname + "_config"]]
        # All the possible configuration options
        fdat = {
            "task_name":         "Ultimatum Game",
            "video_url" :        "https://www.youtube.com/embed/dQw4w9WgXcQ",
        }
        # Whatever is in the config file overwrites these defaults
        dat = {**fdat, **dat}
        # Set the general config data
        po.participant.vars[tname + "_config_dat"] = dat
