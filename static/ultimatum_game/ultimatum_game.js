let effort_ns = new function() {

	let get_start = function() {
		let start = thumb_start;
		if (thumb_start == "random") {
			// Load the slider properties and set a random starting value
			let start = Math.floor(Math.random() * max_val);
			// Make sure we don't start on the goal
			while (start == slider_goal) {
				start = Math.floor(Math.random() * max_val);
			}
		}
		return(start);
	}

	let slider_html = function(id) {
		let html = "";
		const indent = Math.random() * 200;

		html += '<div style = "margin-left:' + indent + 'px;">\n';
		html += '<div class="div_slider">\n';

		html += '<input type="range" id="s' + id + '" class="form-control slider" ';
		html += 'min="0"/>\n';

		html += '</div>\n';
		html += '<div class="current_val">\n';
		html += 'Current Value: <span class="cv" id="cv' + id + '"></span>\n';
		html += '</div>\n';
		html += '</div>\n';
		html += '<br>\n';
		return(html)
	}

	// Set a random angel for the slider
	let set_degree = function(id) {
		let deg = Math.floor(Math.random() * 180);
		$("#s" + id).css('transform', 'rotate(' + deg + 'deg)');
	}

	let clock_ticker = function() {
		// Decrement by 1 second
		let val = $("#time_left").html();
		val -= 1;
		if (val < 0) {
			val = 0;
		} else if (val == 0 && autosubmit) {
			count_correct();
			$("#submit_button").click();
		} else {
			count_correct();
		}
		$("#time_left").html(val);
	}

	let count_correct = function() {
		for (let id = 0; id < nsliders ; id++) {
			// Get the value directly from the slider
			let val = $("#s" + id).val();
			// Save them for recall later
			sprops[id.toString()]["value"] = val;
			sprops[id.toString()]["goal_reached"] = val == slider_goal;
		}
		let val = JSON.stringify(sprops);
		// Set the hidden field
		$("#slider_value").val(val);
	}

	this.submit = function() {
		let time = $("#time_left").html();
		if (time > 0) {
			count_correct();
		}
		// Remove the button type to submit
		$("#submit_button").prop("type", "");
	}

	this.make_sliders = function() {
		// Add the sliders html to the page
		let html = "";
		for (let id = 0; id < nsliders ; id++) {
			html += slider_html(id);
		}
		$("#sliders").html(html);
		
		// Create a dictionary to hold the properties of the sliders
		sprops = {}
		// Set start values, and properties for the different sliders
		for (let id = 0; id < nsliders ; id++) {
			let start = get_start();
			// Set the basic values for the slider
			$("#s" + id).attr({
					"max" : max_val,
					"value" : start,
			});
			// Save them for recall later
			sprops[id.toString()] = {
				start: start,
				value: start,
				goal_reached: start == slider_goal,
			}
			// Set the text showing the current value of the slider
			// as the start value
			$("#cv" + id).html(start);
			// Update the values with every input change 
			$("#s" + id).on("input change", function() {
				let lval = $("#s" + id).val()
				// Set the text showing the current value of the slider
				$("#cv" + id).html(lval);
				// Change the background color if it is the goal value
				if (lval == slider_goal) {
					$("#s" + id).css("background", "green")
				} 
				else {
					$("#s" + id).css("background", "")
				}
			});
		}
		// Set a default slideer_value
		$("#slider_value").val(JSON.stringify(sprops));
		// Start the countdown
		setInterval(clock_ticker, 1000);

	}

	this.mkview = function(dat, full_div, results = 0, show_submit = 1) {
		let html = "For this task you were paid " + dat["money_sym"] + dat["pay_per_goal"];
		html += " per successful slider completion within the time limit. You completed " + dat["total_goals"];
		html += " in time, so your payment for this task is " + dat["money_sym"] + dat["total_pay"] + ".";
		$("#" + full_div).html(html);
	}


}
