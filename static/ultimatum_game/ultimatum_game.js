let ug_ns = new function() {

	let mkmoney = function(dat, scale) {
			let pot_size = dat["pot_size"];
			return("<span style='color:red;font-weight:bold;'>" +
				dat["money_sym"] +
				(pot_size * scale)) + 
				"</span>";
	}

	this.hover_proposal = function(first, enter) {
		if (!enter) {
			// The actual help message
			$("#sc" + (first ? "first" : "second")).html("");
			return;
		} else {
			if (dat["task"] == "propose") {
				let mine  = first ? .5 : .8;
				let yours = first ? .5 : .2;

				let html = "If this proposal is accepted, you will earn " +
					mkmoney(dat, mine) +
					" and your partner will will earn " +
					mkmoney(dat, yours)

				// The actual help message
				$("#sc" + (first ? "first" : "second")).html(html);
				// Empty the other one
				$("#sc" + (first ? "second" : "first")).html("");
			} else  {
				let split = dat["task"] == "a50" ? .5 : .2;
				let accept = "By accepting this proposal, you will earn " +
					mkmoney(dat, split) +
					" and your partner will will earn " +
					mkmoney(dat, 1 - split);

				let reject = "By rejecting this proposal, you will earn " +
					mkmoney(dat, 0) +
					" and your partner will will earn " +
					mkmoney(dat, 0)

				let msg = first ? accept : reject;
				// The actual help message
				$("#sc" + (first ? "first" : "second")).html(msg);
				// Empty the other one
				$("#sc" + (first ? "second" : "first")).html("");
			}
		}
	}

	this.fill_task = function() {
		console.log(dat);

		if (dat["task"] == "propose") {
			console.log("here0");
			$("#pfirst").attr('name',  "proposal_sent");
			$("#pfirst").attr('value', "50");

			$("#psecond").attr('name', "proposal_sent");
			$("#psecond").attr('value', "80");

			$("#hidden_field").attr('name', "proposal_accepted");

			$("#pfirst_label").html("50/50");
			$("#psecond_label").html("80/20");

		} else if (dat["task"] == "a50") {
			console.log("here1");
			$("#pfirst").attr('name', "proposal_accepted");
			$("#pfirst").attr('value', "50");

			$("#psecond").attr('name', "proposal_accepted");
			$("#psecond").attr('value', "0");

			$("#hidden_field").attr('name', "proposal_sent");

			$("#pfirst_label").html("Accept");
			$("#psecond_label").html("Reject");
		} else {
			console.log("here2");
			$("#pfirst").attr('name', "proposal_accepted");
			$("#pfirst").attr('value', "20");

			$("#psecond").attr('name', "proposal_accepted");
			$("#psecond").attr('value', "0");

			$("#hidden_field").attr('name', "proposal_sent");

			$("#pfirst_label").html("Accept");
			$("#psecond_label").html("Reject");
		}
	}

	this.mkview = function(dat, full_div, results = 0, show_submit = 1) {
		let html = "For this task you were randomly selected to be the role of " + dat["role"] + ".";
		html += " When the experiment is completed, you will be randomly assigned a partner, and their choice will determine your final payment."
		$("#" + full_div).html(html);
	}


}
