from otree.api import *
c = Currency

doc = """
    An Ultimatum Game Task
"""

# From me
from pathlib import Path
from random import randint, choice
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
        from_path = static_path.joinpath(Path("static/beliefs_task")).absolute()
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
    num_rounds        = 10
    players_per_group = None

class Subsession(BaseSubsession):
    pass

class Group(BaseGroup):
    pass

class Player(BasePlayer):
    # Need to keep track of the final value of the slider
    slider_goal  = models.IntegerField(initial=-1)
    slider_value = models.StringField()
    time_start   = models.IntegerField(initial = 0)
    time_taken   = models.IntegerField(initial = 0)
    number_goals = models.IntegerField(initial = 0)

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
    form_fields = ["slider_value"]

    @staticmethod
    def is_displayed(player):
        tname = Constants.app_name
        pvars = player.participant.vars
        config = pvars[tname + "_config_dat"]
        return player.round_number <= config["num_pages"]

    @staticmethod
    def vars_for_template(player):
        tname  = Constants.app_name
        htname = Constants.htname
        pvars  = player.participant.vars
        config = pvars[tname + "_config_dat"]

        # Toggle if the goal is randomly selected
        if config["slider_goal"] == "random":
            player.slider_goal = randint(0, config["slider_max"])
        else:
            player.slider_goal = config["slider_goal"]

        # Subjects don't get a benefit from refreshing the page
        if player.time_start == 0:
            player.time_start = int(datetime.datetime.now().timestamp())
            time_left = config["time_limit"]
        else:
            now = datetime.datetime.now().timestamp()
            time_left = config["time_limit"] - int(now - player.time_start)
            time_left = 0 if time_left < 0 else time_left

        return {
            "task_name"   : config["task_name"],
            "slider_goal" : player.slider_goal,
            "time_left"   : time_left,
            "num_pages"   : config["num_pages"],
            "num_sliders" : config["sliders_per_page"],
            "thumb_start" : config["thumb_start"],
            "maxval"      : config["slider_max"],
            "autosubmit"  : config["submit_on_timeout"],
            "source"      : source_for_page(htname),
            "htname"      : htname,
        }

    @staticmethod
    def before_next_page(player, timeout_happened):
        # Save the amount of time the subject took
        # We're currently rounding to integers
        now = datetime.datetime.now().timestamp()
        start = player.time_start
        player.time_taken = int(now - start)

        # Calculate how many goals were reached
        slider_dat = json.loads(player.slider_value)
        goal_num = 0
        for i in slider_dat:
            if slider_dat[i]["goal_reached"]:
                goal_num += 1
        player.number_goals = goal_num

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

        # Get the total number of goals
        total_goals = 0
        for p in player.in_all_rounds():
            total_goals += p.number_goals

        # Get the pay per goal and the total pay
        ppg = pvars[tname + "_config_dat"]["pay_per_slider"]
        total_pay = ppg * total_goals

        # Round to nearst "round_mult" if pay isn't 0, then ensure min_pay is
        # paid out
        rnum = config["round_mult"]
        if total_pay != 0:
            total_pay = round(total_pay / rnum) * rnum
            total_pay = max(total_pay, config["min_pay"])

        dat = {
            "task_name"   : config["task_name"],
            "total_goals" : total_goals,
            "money_sym"   : pvars["money_sym"],
            "pay_per_goal": ppg,
            "total_pay"   : total_pay,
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
