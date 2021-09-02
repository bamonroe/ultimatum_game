from otree.api import *
c = Currency

doc = """
    An Ultimatum Game Task
"""

# From me
from pathlib import Path
from random import choice
import string
import datetime
import json
import yaml
import os
import hashlib

from .helpers import final_payment_text, source_for_page, set_default_vals

# The App name is given by the name of the directory for this app
def get_this_path():
    p = Path(__file__).absolute().parent.name
    return(p)

# Get configs for this app
def get_config(ctype, rfn, ext):
    # Shortcuts
    aname = Constants.app_name
    # Local configs
    lconfig = Path(aname, "configs", ctype)
    lconfig = lconfig.glob("*." + ext)
    lconfig = {fname.stem : rfn(fname) for fname in lconfig}
    # Global configs
    gconfig = Path("configs", aname, ctype).glob("*." + ext)
    gconfig = {fname.stem : rfn(fname) for fname in gconfig}
    # Joined configs
    configs = {**lconfig, **gconfig}
    return configs

# To read yaml files
def read_yaml(fname):
    with open(fname, "r") as stream:
        out = yaml.load(stream, Loader = yaml.CLoader)
    return out

def creating_session(subsession):
    # Configs can be stored in the config folder for this app, which will
    # always include a default configuration, or configs can be stored in a
    # config folder in the main project. The "global" configs from the main
    # project overwrite local configs with the same name.
    if subsession.round_number == 1:
        general_configs = get_config("general", read_yaml, "yml")
        # Save the configurations for later
        tname = Constants.app_name
        subsession.session.vars[tname + "_configs"] = general_configs

        # Create a symlink for the local static files
        static_path = Path(get_this_path())
        from_path = static_path.joinpath(Path("static/ultimatum_game")).absolute()
        to_path = static_path.joinpath(Path("static/" + Constants.htname)).absolute()
        try:
            os.unlink(to_path)
        except:
            pass
        os.symlink(from_path, to_path)


class Constants(BaseConstants):
    # Tasks are doubled up some times, so make things random where the can be, and path dependent otherwise
    name_in_url       = ''.join(choice(string.ascii_lowercase + string.digits) for _ in range(8))
    app_name          = get_this_path()
    htname            = "n" + hashlib.md5(app_name.encode('utf-8')).hexdigest()
    num_rounds        = 3
    players_per_group = None

class Subsession(BaseSubsession):
    pass

class Group(BaseGroup):
    pass

class Player(BasePlayer):
    # Need to keep track of the final value of the slider
    proposal_sent     = models.IntegerField()
    proposal_accepted = models.IntegerField()
    ug_role           = models.StringField()

# PAGES
class Setup(Page):
    @staticmethod
    def is_displayed(player):
        # Set task specific values for this subject
        set_default_vals(player, Constants.app_name)
        return False

class Intro(Page):
    @staticmethod
    def is_displayed(player):
        return player.round_number == 1
    @staticmethod
    def vars_for_template(player):
        tname = Constants.app_name
        pvars = player.participant.vars
        config = pvars[tname + "_config_dat"]

        return {
            "task_name"   : config["task_name"],
            "video_url"   : config["video_url"],
        }

class TaskPage(Page):
    form_model = "player"
    form_fields = ["proposal_sent", "proposal_accepted"]

    @staticmethod
    def vars_for_template(player):
        tname  = Constants.app_name
        htname = Constants.htname
        pvars  = player.participant.vars
        config = pvars[tname + "_config_dat"]
        config["money_sym"] = pvars["money_sym"]

        if player.round_number == 1:
            task = "propose"
        elif player.round_number == 2:
            task = "a50"
        else:
            task = "a80"

        config["task"] = task

        return {
            "task_name"     : config["task_name"],
            "source"        : source_for_page(htname),
            "htname"        : htname,
            "endowment"     : config["endowment"],
            "task"          : task,
            "dat"           : json.dumps(config),
            "money_sym"     : pvars["money_sym"],
        }

class Results(Page):
    @staticmethod
    def is_displayed(player):
        return player.round_number == Constants.num_rounds

    @staticmethod
    def vars_for_template(player):
        tname = Constants.app_name
        htname = Constants.htname
        pvars = player.participant.vars
        config = pvars[tname + "_config_dat"]

        # Randomly select the role of the player
        if tname + "_role" not in pvars:
            role = choice(["proposer", "reciever"])
            player.participant.vars[tname + "_role"] = role
            player.ug_role = role
        else:
            role = pvars[tname + "_role"]

        # Round to nearst "round_mult" if pay isn't 0, then ensure min_pay is
        # paid out
        total_pay = 0

        dat = {
            "task_name"   : config["task_name"],
            "money_sym"   : pvars["money_sym"],
            "total_pay"   : total_pay,
            "role"        : role,
            "final_payment" : {
                "when" : [0],
            }
        }

        fpay = {
            "currency" : dat["money_sym"],
            "amounts" : [total_pay],
        }

        # Get the name of the task shown to subjects
        task_name = config["task_name"]
        # Add this task to the set to be shown on the final page
        player.participant.vars["final_page_tasks"].append(tname)
        # Setup for the final page
        player.participant.vars[tname + "_final_page"] = {
            "results"  : dat,
            "pay_text" : final_payment_text(task_name, fpay),
            "source"   : source_for_page(htname),
            "task_name": task_name,
            "namespace": htname,
        }

        return {"dat" : dat ,
            "source"  : source_for_page(htname),
            "htname"  : htname,
        }


page_sequence = [
    Setup,
    Intro,
    TaskPage,
    Results
]
